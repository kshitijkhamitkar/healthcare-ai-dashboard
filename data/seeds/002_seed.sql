-- Wipe and reload demo data (safe for local demo only)
TRUNCATE beds, er_visits, patient_stays RESTART IDENTITY;

-- 100 beds across departments (~85 occupied => ~85% occupancy)
INSERT INTO beds (department, is_occupied)
SELECT
  (ARRAY['General', 'ICU', 'Surgery', 'Cardiology'])[1 + (g % 4)],
  (g <= 85)
FROM generate_series(1, 100) AS g;

-- ER visits for the last 14 days + today pattern
INSERT INTO er_visits (arrived_at, seen_at, left_without_being_seen, waiting_for_bed)
SELECT
  ts AS arrived_at,
  CASE
    WHEN (abs(hashtext(ts::text)) % 100) < 4 THEN NULL  -- LWBS / not seen
    WHEN (abs(hashtext(ts::text)) % 100) < 12 THEN NULL -- still waiting / boarding-ish
    ELSE ts + ((20 + abs(hashtext(ts::text || 'w')) % 60) || ' minutes')::interval
  END AS seen_at,
  (abs(hashtext(ts::text)) % 100) < 4 AS left_without_being_seen,
  (abs(hashtext(ts::text)) % 100) BETWEEN 4 AND 11 AS waiting_for_bed
FROM (
  SELECT
    date_trunc('day', CURRENT_DATE - (d || ' days')::interval)
      + ((h || ' hours')::interval)
      + (((abs(hashtext(d::text || '-' || h::text)) % 50) || ' minutes')::interval) AS ts
  FROM generate_series(0, 13) AS d
  CROSS JOIN generate_series(8, 22) AS h
  WHERE (abs(hashtext(d::text || ':' || h::text)) % 3) <> 0  -- uneven arrivals
) arrivals;

-- Boost "today" ER volume a bit so the dashboard feels alive
INSERT INTO er_visits (arrived_at, seen_at, left_without_being_seen, waiting_for_bed)
SELECT
  date_trunc('day', CURRENT_TIMESTAMP)
    + ((8 + (g % 12)) || ' hours')::interval
    + (((g * 7) % 55) || ' minutes')::interval AS arrived_at,
  CASE
    WHEN g % 25 = 0 THEN NULL
    WHEN g % 17 = 0 THEN NULL
    ELSE
      date_trunc('day', CURRENT_TIMESTAMP)
        + ((8 + (g % 12)) || ' hours')::interval
        + ((((g * 7) % 55) + 25 + (g % 40)) || ' minutes')::interval
  END AS seen_at,
  (g % 25 = 0) AS left_without_being_seen,
  (g % 17 = 0) AS waiting_for_bed
FROM generate_series(1, 120) AS g;

-- Inpatient stays over ~90 days (fake patient ids only)
INSERT INTO patient_stays (fake_patient_id, admitted_at, discharged_at, department)
SELECT
  'P' || lpad(((g % 180) + 1)::text, 4, '0') AS fake_patient_id,
  (CURRENT_DATE - ((g % 90) || ' days')::interval)
    + ((8 + (g % 10)) || ' hours')::interval AS admitted_at,
  CASE
    WHEN g % 11 = 0 THEN NULL -- still admitted
    ELSE
      (CURRENT_DATE - ((g % 90) || ' days')::interval)
        + (((3 + (g % 8))) || ' days')::interval
        + ((10 + (g % 8)) || ' hours')::interval
  END AS discharged_at,
  (ARRAY['General', 'ICU', 'Surgery', 'Cardiology'])[1 + (g % 4)] AS department
FROM generate_series(1, 400) AS g;

-- Extra discharges dated "today"
INSERT INTO patient_stays (fake_patient_id, admitted_at, discharged_at, department)
SELECT
  'P' || lpad((200 + g)::text, 4, '0'),
  CURRENT_TIMESTAMP - ((3 + (g % 5)) || ' days')::interval,
  date_trunc('day', CURRENT_TIMESTAMP) + ((10 + g) || ' hours')::interval,
  (ARRAY['General', 'Surgery', 'Cardiology'])[1 + (g % 3)]
FROM generate_series(1, 55) AS g;

-- Intentional 30-day returns (same fake patient leaves, then comes back)
INSERT INTO patient_stays (fake_patient_id, admitted_at, discharged_at, department)
SELECT
  'P' || lpad(g::text, 4, '0'),
  CURRENT_DATE - INTERVAL '40 days' + ((g % 5) || ' days')::interval,
  CURRENT_DATE - INTERVAL '35 days' + ((g % 5) || ' days')::interval,
  'General'
FROM generate_series(1, 20) AS g;

INSERT INTO patient_stays (fake_patient_id, admitted_at, discharged_at, department)
SELECT
  'P' || lpad(g::text, 4, '0'),
  CURRENT_DATE - INTERVAL '20 days' + ((g % 5) || ' days')::interval,
  CURRENT_DATE - INTERVAL '16 days' + ((g % 5) || ' days')::interval,
  'General'
FROM generate_series(1, 20) AS g;
