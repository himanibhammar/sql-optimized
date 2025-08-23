WITH latest activity AS (
SELECT guid,
MAX(last_active_dt) AS max_last_dt,
MIN(fist_acco_reg_dt) AS first_purchase_dt
FROM bigdata-sa-data.bps_mart.dvc_mst_bas
GROUP BY guid
),
Inactive_users AS (
SELECT guid, max_last_dt, first_purchase_dt
FROM latest_activity
WHERE DATE (max_last_dt) < DATE_ADD(CURRENI_DATE () , INTERVAL - 62 DAY)
) ,
device_usage_stats AS (
SELECT iu.guid,
	TIMESTAMP_DIFF (safe. PARSE_TIMESTAMP ('%Y-%m-%d', MAX(t.last_active_dt)),
	safe.PARSE_TIMESTAMP('%Y-%m-%d %H:%M:%S', MIN(t.fist_acco_reg dt)) , DAY) AS usage_duration,
	COUNT(DISTINCT t.dvc_modl_id) AS different_devices_used
FROM
Inactive_users iu
JOIN
'bigdata-sa-data.bps_mart'.'dvc_mst_bas' t
ON iu.guid = t.guid
GROUP BY iu.guid
--iu. first_purchase_dt, iu.max_last_dt
)

SELECT different_devices_used, ROUND(AVG (usage_duration), 2) AS avg_usage duration 
FROM device_usage_stats
WHERE usage_duration IS NOT NULL 
GROUP BY different_devices_used
ORDER BY different_devices_used;