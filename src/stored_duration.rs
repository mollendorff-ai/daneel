//! Serde adapter for stored [`SignedDuration`] values
//!
//! Saved identities and checkpoints hold durations as `[seconds, nanoseconds]`,
//! with the nanoseconds always in `0..1_000_000_000`. jiff's own serde format is
//! an ISO 8601 string, which could not read that data, so fields that are
//! serialized use `#[serde(with = "crate::stored_duration")]`.

use jiff::SignedDuration;
use serde::{de::Error, Deserialize, Deserializer, Serialize, Serializer};

const NANOS_PER_SEC: i32 = 1_000_000_000;

/// Serialize as `[seconds, nanoseconds]`.
///
/// # Errors
///
/// Returns the serializer's error if writing fails.
pub fn serialize<S: Serializer>(value: &SignedDuration, serializer: S) -> Result<S::Ok, S::Error> {
    let mut secs = value.as_secs();
    let mut nanos = value.subsec_nanos();
    // jiff gives both parts the same sign; the stored form borrows a second.
    if nanos < 0 {
        secs = secs.saturating_sub(1);
        nanos += NANOS_PER_SEC;
    }
    (secs, nanos).serialize(serializer)
}

/// Deserialize from `[seconds, nanoseconds]`.
///
/// # Errors
///
/// Returns an error if the input is not a pair, or the nanoseconds are out of range.
pub fn deserialize<'de, D: Deserializer<'de>>(deserializer: D) -> Result<SignedDuration, D::Error> {
    let (secs, nanos) = <(i64, i32)>::deserialize(deserializer)?;
    if !(0..NANOS_PER_SEC).contains(&nanos) {
        return Err(D::Error::custom("duration nanoseconds out of range"));
    }
    SignedDuration::from_secs(secs)
        .checked_add(SignedDuration::from_nanos(i64::from(nanos)))
        .ok_or_else(|| D::Error::custom("duration out of range"))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[derive(Debug, PartialEq, Serialize, Deserialize)]
    struct Stored(#[serde(with = "super")] SignedDuration);

    #[test]
    fn keeps_the_stored_format() {
        for (value, json) in [
            (SignedDuration::ZERO, "[0,0]"),
            (SignedDuration::from_millis(1_500), "[1,500000000]"),
            (SignedDuration::from_millis(-1_500), "[-2,500000000]"),
            (SignedDuration::from_secs(-3), "[-3,0]"),
        ] {
            assert_eq!(serde_json::to_string(&Stored(value)).unwrap(), json);
            assert_eq!(serde_json::from_str::<Stored>(json).unwrap(), Stored(value));
        }
    }

    #[test]
    fn rejects_bad_input() {
        for json in ["[0,-1]", "[0,1000000000]", "\"PT1S\""] {
            assert!(serde_json::from_str::<Stored>(json).is_err(), "{json}");
        }
    }

    #[test]
    fn reads_an_identity_saved_before_jiff() {
        let json = r#"{"name":"DANEEL","created_at":"2025-12-19T10:30:00.123456789Z",
            "experience_count":3,"milestone_count":1,"uptime":[90,5]}"#;
        let identity: crate::actors::continuity::types::Identity =
            serde_json::from_str(json).unwrap();

        assert_eq!(identity.uptime, SignedDuration::new(90, 5));
        assert_eq!(
            identity.created_at.to_string(),
            "2025-12-19T10:30:00.123456789Z"
        );
    }
}
