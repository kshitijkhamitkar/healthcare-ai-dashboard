from .db import get_connection


def fetch_kpis() -> list[dict]:
    """Compute the 8 dashboard KPIs from Postgres (synthetic data)."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                SELECT COUNT(*)::int
                FROM er_visits
                WHERE arrived_at::date = CURRENT_DATE
                """
            )
            er_arrivals = cur.fetchone()[0]

            cur.execute(
                """
                SELECT ROUND(AVG(EXTRACT(EPOCH FROM (seen_at - arrived_at)) / 60.0))::int
                FROM er_visits
                WHERE seen_at IS NOT NULL
                  AND arrived_at::date = CURRENT_DATE
                """
            )
            er_wait = cur.fetchone()[0] or 0

            cur.execute(
                """
                SELECT
                  ROUND(100.0 * SUM(CASE WHEN is_occupied THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0))::int,
                  COUNT(*)::int
                FROM beds
                """
            )
            occupancy_pct, bed_count = cur.fetchone()
            occupancy_pct = occupancy_pct or 0

            cur.execute(
                """
                SELECT ROUND(AVG(EXTRACT(EPOCH FROM (discharged_at - admitted_at)) / 86400.0)::numeric, 1)
                FROM patient_stays
                WHERE discharged_at IS NOT NULL
                """
            )
            avg_stay = cur.fetchone()[0] or 0

            cur.execute(
                """
                SELECT COUNT(*)::int
                FROM patient_stays
                WHERE discharged_at::date = CURRENT_DATE
                """
            )
            discharges = cur.fetchone()[0]

            cur.execute(
                """
                SELECT COUNT(*)::int
                FROM er_visits
                WHERE waiting_for_bed = TRUE
                """
            )
            waiting_for_bed = cur.fetchone()[0]

            cur.execute(
                """
                WITH discharges AS (
                  SELECT fake_patient_id, discharged_at
                  FROM patient_stays
                  WHERE discharged_at IS NOT NULL
                    AND discharged_at >= CURRENT_DATE - INTERVAL '60 days'
                ),
                returns AS (
                  SELECT DISTINCT d.fake_patient_id
                  FROM discharges d
                  JOIN patient_stays s
                    ON s.fake_patient_id = d.fake_patient_id
                   AND s.admitted_at > d.discharged_at
                   AND s.admitted_at <= d.discharged_at + INTERVAL '30 days'
                )
                SELECT
                  CASE
                    WHEN (SELECT COUNT(*) FROM discharges) = 0 THEN 0
                    ELSE ROUND(
                      100.0 * (SELECT COUNT(*) FROM returns)
                      / (SELECT COUNT(DISTINCT fake_patient_id) FROM discharges),
                      1
                    )
                  END
                """
            )
            return_rate = cur.fetchone()[0] or 0

            cur.execute(
                """
                SELECT
                  CASE
                    WHEN COUNT(*) = 0 THEN 0
                    ELSE ROUND(
                      100.0 * SUM(CASE WHEN left_without_being_seen THEN 1 ELSE 0 END) / COUNT(*),
                      1
                    )
                  END
                FROM er_visits
                WHERE arrived_at::date = CURRENT_DATE
                """
            )
            lwbs_rate = cur.fetchone()[0] or 0

    return [
        {
            "id": "er_arrivals",
            "name": "ER Arrivals",
            "value": str(er_arrivals),
            "unit": "today",
            "hint": "People who came to ER",
        },
        {
            "id": "er_wait_time",
            "name": "ER Wait Time",
            "value": str(er_wait),
            "unit": "min",
            "hint": "Average minutes before doctor",
        },
        {
            "id": "bed_occupancy",
            "name": "Bed Occupancy %",
            "value": f"{occupancy_pct}%",
            "unit": f"{bed_count} beds",
            "hint": "How full the hospital is",
        },
        {
            "id": "average_stay",
            "name": "Average Stay",
            "value": str(avg_stay),
            "unit": "days",
            "hint": "How long patients stay",
        },
        {
            "id": "discharges",
            "name": "Discharges",
            "value": str(discharges),
            "unit": "today",
            "hint": "Patients who left today",
        },
        {
            "id": "waiting_for_bed",
            "name": "Waiting for Bed",
            "value": str(waiting_for_bed),
            "unit": "patients",
            "hint": "ER patients waiting for a room",
        },
        {
            "id": "return_rate_30d",
            "name": "30-Day Return Rate",
            "value": f"{return_rate}%",
            "unit": "returned",
            "hint": "Came back within 30 days",
        },
        {
            "id": "lwbs",
            "name": "Left Without Being Seen",
            "value": f"{lwbs_rate}%",
            "unit": "of ER visits",
            "hint": "Quit waiting in ER",
        },
    ]
