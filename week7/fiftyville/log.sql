.headers on
.mode column

WITH crime AS (
  SELECT year, month, day
  FROM crime_scene_reports
  WHERE description LIKE '%CS50 duck%'
    AND year = 2024 AND month = 7 AND day = 28
  LIMIT 1
),

-- 1) Saídas do estacionamento na janela 10:15–10:25 no dia do crime
exits AS (
  SELECT DISTINCT b.license_plate
  FROM bakery_security_logs b
  JOIN crime c
    ON b.year=c.year AND b.month=c.month AND b.day=c.day
  WHERE b.hour = 10 AND b.minute BETWEEN 15 AND 25
    AND lower(b.activity) = 'exit'
),

exit_people AS (
  SELECT p.id, p.name, p.phone_number, p.passport_number, p.license_plate
  FROM people p
  JOIN exits e ON e.license_plate = p.license_plate
),

-- 2) Saques na Leggett Street no dia do crime
atm_withdrawers AS (
  SELECT DISTINCT p.id
  FROM atm_transactions a
  JOIN bank_accounts b ON b.account_number = a.account_number
  JOIN people p       ON p.id = b.person_id
  JOIN crime c        ON a.year=c.year AND a.month=c.month AND a.day=c.day
  WHERE a.atm_location = 'Leggett Street'
    AND a.transaction_type = 'withdraw'
),

-- 3) Ligações curtas (<60s) no dia do crime
short_callers AS (
  SELECT DISTINCT pc.caller
  FROM phone_calls pc
  JOIN crime c
    ON pc.year=c.year AND pc.month=c.month AND pc.day=c.day
  WHERE pc.duration < 60
),

-- 4) Candidatos: saiu da padaria + sacou no ATM + fez ligação curta
candidates AS (
  SELECT DISTINCT ep.id, ep.name, ep.phone_number, ep.passport_number
  FROM exit_people ep
  JOIN atm_withdrawers aw ON aw.id = ep.id
  JOIN short_callers sc    ON sc.caller = ep.phone_number
),

-- 5) 1º voo do dia seguinte (2024-07-29) saindo de Fiftyville
fiftyville AS (
  SELECT id AS airport_id FROM airports WHERE city = 'Fiftyville' LIMIT 1
),
earliest_flight AS (
  SELECT f.id, f.destination_airport_id
  FROM flights f
  JOIN fiftyville fv ON fv.airport_id = f.origin_airport_id
  WHERE f.year = 2024 AND f.month = 7 AND f.day = 29
  ORDER BY f.hour, f.minute
  LIMIT 1
),

-- 6) Ladrão: candidato que embarcou nesse voo
thief AS (
  SELECT c.name, c.phone_number
  FROM candidates c
  JOIN passengers ps ON ps.passport_number = c.passport_number
  JOIN earliest_flight ef ON ef.id = ps.flight_id
  LIMIT 1
),

-- 7) Destino
destination AS (
  SELECT a.city
  FROM airports a
  JOIN earliest_flight ef ON ef.destination_airport_id = a.id
),

-- 8) Cúmplice: quem recebeu a ligação curta do ladrão no dia do crime
accomplice AS (
  SELECT DISTINCT p2.name
  FROM phone_calls pc
  JOIN thief t  ON pc.caller = t.phone_number
  JOIN people p2 ON p2.phone_number = pc.receiver
  JOIN crime c ON pc.year=c.year AND pc.month=c.month AND pc.day=c.day
  WHERE pc.duration < 60
)

SELECT
  (SELECT name FROM thief)           AS thief_name,
  (SELECT city FROM destination)     AS destination_city,
  (SELECT name FROM accomplice)      AS accomplice_name;
