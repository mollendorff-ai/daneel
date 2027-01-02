//! Sleep Actor - Memory Consolidation (ADR-023)
//!
//! Keeps the sleep state and says when it is time to dream. Only part of
//! ADR-023 is built: see the correction at the top of that ADR.
//!
//! # Background
//!
//! ADR-023 takes its ideas from research on human sleep (replay, NREM and REM
//! stages, synaptic homeostasis). TMI itself says nothing about dreams
//! (ADR-063). The words below name what the design borrowed. They do not say
//! that the code models these things.
//!
//! # What this actor does
//!
//! 1. **Entry conditions**: answers whether a dream should start
//!    (`CheckSleepConditions`, `EnterSleep`).
//! 2. **Stage and multiplier**: names the current stage and gives its strength
//!    multiplier (`GetConsolidationParams`).
//!
//! # What it does not do
//!
//! - **It does not select memories.** The caller (`src/main.rs`) asks
//!   `MemoryDb::get_replay_candidates`, which returns the first matches and
//!   sorts only those by priority. Priority does not choose what is replayed.
//! - **It does not strengthen memories.** The caller does, by the same amount
//!   for every memory in the batch.
//! - **Nothing prunes or decays.** `prune_threshold`, `decay_per_cycle` and
//!   `interleave_ratio` in `SleepConfig` are read by no code. The flags
//!   `prioritize_emotional` and `pruning_enabled` in `ConsolidationParams`
//!   are set here and read by no caller.
//! - **The running program never reaches deep sleep or the dreaming stage.**
//!   It uses `SleepConfig::mini_dream`, where the whole cycle is light sleep.
//!
//! # Usage
//!
//! ```no_run
//! use daneel::actors::sleep::{SleepActor, SleepMessage};
//! use ractor::Actor;
//!
//! # async fn example() -> Result<(), Box<dyn std::error::Error>> {
//! let (actor_ref, _) = Actor::spawn(None, SleepActor::default(), ()).await?;
//!
//! // Check if sleep should begin
//! let should_sleep = actor_ref.call(
//!     |reply| SleepMessage::CheckSleepConditions { reply },
//!     None
//! ).await?;
//! # Ok(())
//! # }
//! ```

pub mod types;

#[cfg(test)]
mod tests;

use ractor::{Actor, ActorProcessingErr, ActorRef};
use std::time::Instant;

pub use types::*;

/// Sleep Actor State
#[derive(Debug)]
pub struct SleepState {
    /// Current sleep state
    state: types::SleepState,

    /// Configuration
    config: SleepConfig,

    /// Last activity timestamp
    last_activity: Instant,

    /// When we started being awake
    awake_since: Instant,

    /// Accumulated sleep summary
    current_summary: Option<SleepSummary>,

    /// Number of memories pending consolidation (estimated)
    consolidation_queue_estimate: usize,

    /// Progress through current sleep cycle (ticks)
    sleep_ticks: u32,
}

impl SleepState {
    /// Create new awake state
    fn new(config: SleepConfig) -> Self {
        let now = Instant::now();
        Self {
            state: types::SleepState::Awake,
            config,
            last_activity: now,
            awake_since: now,
            current_summary: None,
            consolidation_queue_estimate: 0,
            sleep_ticks: 0,
        }
    }

    /// Check if sleep conditions are met
    #[allow(clippy::cast_possible_truncation)] // Clamped to u64::MAX, truncation impossible
    fn should_sleep(&self) -> bool {
        if self.state != types::SleepState::Awake {
            return false;
        }

        // Saturating to u64::MAX is fine - if we've been idle longer than ~584 million years, it's time to sleep
        let idle_duration = self
            .last_activity
            .elapsed()
            .as_millis()
            .min(u128::from(u64::MAX)) as u64;
        let awake_duration = self
            .awake_since
            .elapsed()
            .as_millis()
            .min(u128::from(u64::MAX)) as u64;

        // When threshold is 0, the check is disabled (bypassed).
        // This lets mini_dream config trigger purely on queue size.
        let idle_trigger =
            self.config.idle_threshold_ms == 0 || idle_duration > self.config.idle_threshold_ms;
        // When min_awake is 0, awake duration is not a trigger (disabled).
        let awake_trigger = self.config.min_awake_duration_ms > 0
            && awake_duration > self.config.min_awake_duration_ms;
        let queue_trigger =
            self.consolidation_queue_estimate >= self.config.min_consolidation_queue;

        // Enter sleep if idle AND (awake long enough OR queue is large)
        idle_trigger && (awake_trigger || queue_trigger)
    }

    /// Check if current state is interruptible
    const fn is_interruptible(&self) -> bool {
        matches!(
            self.state,
            types::SleepState::Awake
                | types::SleepState::EnteringSleep
                | types::SleepState::LightSleep
                | types::SleepState::Waking
        )
    }

    /// Enter sleep mode
    fn enter_sleep(&mut self) -> SleepResult {
        if self.state != types::SleepState::Awake {
            return SleepResult::AlreadySleeping;
        }

        if !self.should_sleep() {
            return SleepResult::ConditionsNotMet {
                reason: "Sleep conditions not met".to_string(),
            };
        }

        self.state = types::SleepState::EnteringSleep;
        self.current_summary = Some(SleepSummary::default());
        SleepResult::Started
    }

    /// Wake up
    fn wake(&mut self) -> SleepSummary {
        let summary = self.current_summary.take().unwrap_or_default();

        self.state = types::SleepState::Awake;
        self.awake_since = Instant::now();
        self.last_activity = Instant::now();

        summary
    }

    /// Record activity (resets idle timer)
    fn record_activity(&mut self) {
        self.last_activity = Instant::now();
    }

    /// Increment consolidation queue estimate
    const fn increment_queue(&mut self) {
        self.consolidation_queue_estimate += 1;
    }

    /// Clear consolidation queue after sleep
    const fn clear_queue(&mut self) {
        self.consolidation_queue_estimate = 0;
    }

    /// Transition to next sleep phase
    ///
    /// Updates state based on tick count.
    /// Cycle: Light (20%) -> Deep (50%) -> Dream (30%)
    #[allow(clippy::cast_precision_loss)]
    fn advance_sleep_phase(&mut self) {
        if self.state == types::SleepState::Awake || self.state == types::SleepState::Waking {
            return;
        }

        self.sleep_ticks += 1;
        let cycle_len = 100; // Arbitrary ticks per cycle
        let progress = (self.sleep_ticks % cycle_len) as f32 / cycle_len as f32;

        self.state = match progress {
            x if x < self.config.light_sleep_duration_pct => types::SleepState::LightSleep,
            x if x < 0.7 => types::SleepState::DeepSleep, // 20% to 70% is Deep Sleep
            _ => types::SleepState::Dreaming,             // 70% to 100% is the dreaming stage
        };
    }

    /// Get consolidation parameters for current state
    ///
    /// Callers use only `multiplier`. `prioritize_emotional` and
    /// `pruning_enabled` are set and read by no caller: nothing is selected
    /// by feeling and nothing is pruned.
    fn get_consolidation_params(&mut self) -> ConsolidationParams {
        // Auto-advance phase on each query (simulating time passing)
        if self.state != types::SleepState::Awake {
            self.advance_sleep_phase();
        }

        ConsolidationParams {
            multiplier: self.state.consolidation_multiplier(),
            prioritize_emotional: self.state == types::SleepState::Dreaming,
            pruning_enabled: self.state == types::SleepState::DeepSleep,
        }
    }

    /// Add cycle report to summary
    ///
    /// Not called by any code outside tests: the dream in `src/main.rs` builds
    /// no cycle report, so the summary that `wake` returns is empty.
    #[allow(dead_code)]
    fn add_cycle_report(&mut self, report: &SleepCycleReport) {
        if let Some(ref mut summary) = self.current_summary {
            summary.add_cycle(report);
        }
    }
}

/// The Sleep Actor
///
/// Keeps the sleep state and says when to dream. The dream itself (fetching,
/// strengthening, linking) is done by the caller in `src/main.rs`.
#[derive(Debug, Default)]
pub struct SleepActor {
    config: SleepConfig,
}

impl SleepActor {
    /// Create with custom config
    #[must_use]
    pub const fn with_config(config: SleepConfig) -> Self {
        Self { config }
    }
}

#[ractor::async_trait]
impl Actor for SleepActor {
    type Msg = SleepMessage;
    type State = SleepState;
    type Arguments = ();

    async fn pre_start(
        &self,
        _myself: ActorRef<Self::Msg>,
        _args: Self::Arguments,
    ) -> Result<Self::State, ActorProcessingErr> {
        Ok(SleepState::new(self.config.clone()))
    }

    async fn handle(
        &self,
        _myself: ActorRef<Self::Msg>,
        message: Self::Msg,
        state: &mut Self::State,
    ) -> Result<(), ActorProcessingErr> {
        match message {
            SleepMessage::CheckSleepConditions { reply } => {
                let should_sleep = state.should_sleep();
                let _ = reply.send(should_sleep);
            }

            SleepMessage::EnterSleep { reply } => {
                let result = state.enter_sleep();
                let _ = reply.send(result);
            }

            SleepMessage::Wake { reply } => {
                let summary = state.wake();
                state.clear_queue();
                let _ = reply.send(summary);
            }

            SleepMessage::GetState { reply } => {
                let _ = reply.send(state.state);
            }

            SleepMessage::ExternalStimulus { stimulus: _, reply } => {
                if state.is_interruptible() {
                    state.record_activity();
                    if state.state != types::SleepState::Awake {
                        state.state = types::SleepState::Waking;
                    }
                    let _ = reply.send(true);
                } else {
                    // In protected sleep, ignore stimulus
                    let _ = reply.send(false);
                }
            }

            SleepMessage::RecordActivity => {
                state.record_activity();
                state.increment_queue();
            }

            SleepMessage::GetConfig { reply } => {
                let _ = reply.send(state.config.clone());
            }

            SleepMessage::UpdateConfig { config, reply } => {
                state.config = config;
                let _ = reply.send(());
            }

            SleepMessage::GetConsolidationParams { reply } => {
                let params = state.get_consolidation_params();
                let _ = reply.send(params);
            }
        }

        Ok(())
    }
}
