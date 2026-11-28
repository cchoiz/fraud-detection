import pandas as pd

from analyze_fraud import summarize_results


def test_summary_shows_all_labels_in_order_with_loss_dollars():
    scored = pd.DataFrame(
        {
            "transaction_id": [1, 2, 3],
            "risk_label": ["high", "low", "high"],
            "amount_usd": [100.0, 20.0, 300.0],
        }
    )
    chargebacks = pd.DataFrame({"transaction_id": [1], "loss_amount_usd": [100.0]})

    summary = summarize_results(scored, chargebacks).set_index("risk_label")

    # Business order, and the empty "medium" group is still shown.
    assert list(summary.index) == ["low", "medium", "high"]
    assert summary.loc["medium", "transactions"] == 0
    assert summary.loc["medium", "chargeback_rate"] == 0

    assert summary.loc["high", "chargebacks"] == 1
    assert summary.loc["high", "fraud_loss_usd"] == 100.0
    assert summary.loc["high", "chargeback_rate"] == 0.5
    assert summary.loc["low", "fraud_loss_usd"] == 0
