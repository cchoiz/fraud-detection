from risk_rules import label_risk, score_transaction


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_large_amount_adds_risk():
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 1200,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    assert score_transaction(tx) >= 25


def low_risk_tx(**overrides):
    """A transaction with no risk signals; each test turns on one signal."""
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 50,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
        "merchant_category": "grocery",
    }
    tx.update(overrides)
    return tx


def test_baseline_transaction_scores_zero():
    assert score_transaction(low_risk_tx()) == 0


def test_risky_device_adds_risk():
    assert score_transaction(low_risk_tx(device_risk_score=70)) == 25
    assert score_transaction(low_risk_tx(device_risk_score=40)) == 10


def test_international_adds_risk():
    assert score_transaction(low_risk_tx(is_international=1)) == 15


def test_high_velocity_adds_risk():
    assert score_transaction(low_risk_tx(velocity_24h=6)) == 20
    assert score_transaction(low_risk_tx(velocity_24h=3)) == 5


def test_failed_logins_add_risk():
    assert score_transaction(low_risk_tx(failed_logins_24h=5)) == 20
    assert score_transaction(low_risk_tx(failed_logins_24h=2)) == 10


def test_prior_chargebacks_add_risk():
    assert score_transaction(low_risk_tx(prior_chargebacks=2)) == 20
    assert score_transaction(low_risk_tx(prior_chargebacks=1)) == 5


def test_large_amount_tiers():
    assert score_transaction(low_risk_tx(amount_usd=1000)) == 25
    assert score_transaction(low_risk_tx(amount_usd=500)) == 10


def test_risky_merchants_add_risk():
    assert score_transaction(low_risk_tx(merchant_category="gift_cards")) == 15
    assert score_transaction(low_risk_tx(merchant_category="crypto")) == 15
    assert score_transaction(low_risk_tx(merchant_category="electronics")) == 0


def test_score_is_capped_at_100():
    tx = low_risk_tx(
        device_risk_score=90,
        is_international=1,
        amount_usd=2000,
        velocity_24h=10,
        failed_logins_24h=8,
        prior_chargebacks=3,
        merchant_category="crypto",
    )
    assert score_transaction(tx) == 100


def test_typical_fraud_pattern_is_flagged_high():
    # Risky device + international + high velocity + many failed logins.
    tx = low_risk_tx(
        device_risk_score=81, is_international=1, velocity_24h=6, failed_logins_24h=5
    )
    assert label_risk(score_transaction(tx)) == "high"
