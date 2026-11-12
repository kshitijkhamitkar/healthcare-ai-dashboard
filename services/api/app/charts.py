from .db import get_connection


def fetch_charts() -> dict:
    """Return chart series for the Day 3 dashboard."""
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(
                """
                WITH days AS (
                  SELECT generate_series(
                    CURRENT_DATE - INTERVAL '13 days',
                    CURRENT_DATE,
                    INTERVAL '1 day'
                  )::date AS day
                )
                SELECT
                  to_char(d.day, 'Mon DD') AS label,
                  d.day::text AS day,
                  COALESCE(COUNT(e.id), 0)::int AS er_arrivals,
                  COALESCE(
                    ROUND(AVG(EXTRACT(EPOCH FROM (e.seen_at - e.arrived_at)) / 60.0))::int,
                    0
                  ) AS avg_wait_min,
                  COALESCE(
                    SUM(CASE WHEN e.left_without_being_seen THEN 1 ELSE 0 END),
                    0
                  )::int AS lwbs_count,
                  COALESCE(
                    SUM(CASE WHEN e.waiting_for_bed THEN 1 ELSE 0 END),
                    0
                  )::int AS waiting_for_bed
                FROM days d
                LEFT JOIN er_visits e
                  ON e.arrived_at::date = d.day
                GROUP BY d.day
                ORDER BY d.day
                """
            )
            er_rows = cur.fetchall()

            cur.execute(
                """
                WITH days AS (
                  SELECT generate_series(
                    CURRENT_DATE - INTERVAL '13 days',
                    CURRENT_DATE,
                    INTERVAL '1 day'
                  )::date AS day
                )
                SELECT
                  to_char(d.day, 'Mon DD') AS label,
                  d.day::text AS day,
                  COALESCE(a.admissions, 0)::int AS admissions,
                  COALESCE(b.discharges, 0)::int AS discharges
                FROM days d
                LEFT JOIN (
                  SELECT admitted_at::date AS day, COUNT(*)::int AS admissions
                  FROM patient_stays
                  GROUP BY 1
                ) a ON a.day = d.day
                LEFT JOIN (
                  SELECT discharged_at::date AS day, COUNT(*)::int AS discharges
                  FROM patient_stays
                  WHERE discharged_at IS NOT NULL
                  GROUP BY 1
                ) b ON b.day = d.day
                ORDER BY d.day
                """
            )
            flow_rows = cur.fetchall()

            cur.execute(
                """
                SELECT
                  SUM(CASE WHEN is_occupied THEN 1 ELSE 0 END)::int AS occupied,
                  SUM(CASE WHEN NOT is_occupied THEN 1 ELSE 0 END)::int AS free
                FROM beds
                """
            )
            occupied, free = cur.fetchone()

            cur.execute(
                """
                SELECT
                  department,
                  SUM(CASE WHEN is_occupied THEN 1 ELSE 0 END)::int AS occupied,
                  COUNT(*)::int AS total
                FROM beds
                GROUP BY department
                ORDER BY department
                """
            )
            dept_rows = cur.fetchall()

    return {
        "erTrend": [
            {
                "label": row[0],
                "day": row[1],
                "erArrivals": row[2],
                "avgWaitMin": row[3],
                "lwbsCount": row[4],
                "waitingForBed": row[5],
            }
            for row in er_rows
        ],
        "patientFlow": [
            {
                "label": row[0],
                "day": row[1],
                "admissions": row[2],
                "discharges": row[3],
            }
            for row in flow_rows
        ],
        "bedStatus": [
            {"name": "Occupied", "value": occupied or 0},
            {"name": "Free", "value": free or 0},
        ],
        "bedsByDepartment": [
            {
                "department": row[0],
                "occupied": row[1],
                "total": row[2],
                "occupancyPct": round(100.0 * row[1] / row[2], 1) if row[2] else 0,
            }
            for row in dept_rows
        ],
    }
