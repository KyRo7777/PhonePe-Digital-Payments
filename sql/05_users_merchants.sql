-- Registered users per registered merchant by state, Q2 2026 (high = merchants lag users).
SELECT u.state,
       u.registered_count                               AS users,
       m.registered_count                               AS merchants,
       1.0 * u.registered_count / m.registered_count    AS users_per_merchant
FROM aggregated_user u
JOIN aggregated_merchant m
  ON u.state = m.state AND u.year = m.year AND u.quarter = m.quarter
WHERE u.year = 2026 AND u.quarter = 2
ORDER BY users_per_merchant DESC;
