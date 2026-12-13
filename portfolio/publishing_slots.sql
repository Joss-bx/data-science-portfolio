SELECT
    split,
    weekday,
    slot,
    COUNT(*) AS posts,
    SUM(impressions) AS impressions,
    SUM(engagements) AS engagements,
    1.0 * SUM(engagements) / NULLIF(SUM(impressions), 0) AS engagement_rate
FROM post_events
GROUP BY split, weekday, slot
ORDER BY split, weekday, slot;
