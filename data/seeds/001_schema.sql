-- Simple hospital ops tables (synthetic / fake IDs only)

CREATE TABLE IF NOT EXISTS beds (
  id SERIAL PRIMARY KEY,
  department TEXT NOT NULL,
  is_occupied BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS er_visits (
  id SERIAL PRIMARY KEY,
  arrived_at TIMESTAMPTZ NOT NULL,
  seen_at TIMESTAMPTZ,
  left_without_being_seen BOOLEAN NOT NULL DEFAULT FALSE,
  waiting_for_bed BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE IF NOT EXISTS patient_stays (
  id SERIAL PRIMARY KEY,
  fake_patient_id TEXT NOT NULL,
  admitted_at TIMESTAMPTZ NOT NULL,
  discharged_at TIMESTAMPTZ,
  department TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_er_visits_arrived_at ON er_visits (arrived_at);
CREATE INDEX IF NOT EXISTS idx_patient_stays_admitted_at ON patient_stays (admitted_at);
CREATE INDEX IF NOT EXISTS idx_patient_stays_discharged_at ON patient_stays (discharged_at);
CREATE INDEX IF NOT EXISTS idx_patient_stays_fake_id ON patient_stays (fake_patient_id);
