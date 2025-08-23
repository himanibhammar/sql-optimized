--Extracting the AI event data for various apps
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_samsung_notes' as
(SELECT 'Samsung Notes' as app_name,
deviceid,
cyymmdd,
CASE
	WHEN model_id like "%SM-S921%" THEN 'Galaxy S24'
	WHEN model_id like '%SM-S928%' THEN 'Galaxy S24 Ultra'
	WHEN model_id like '%SM-S926%' THEN 'Galaxy S24+'
	WHEN model_id like '%SM-S911%' THEN 'Galaxy S23'
	WHEN model_id like '%SM-S918%' THEN 'Galaxy S23 Ultra'
	WHEN model_id like 'SSM-S916%' THEN 'Galaxy S23+'
	WHEN model_id like '%SM-F731%' THEN 'Galaxy Z Flip5'
	WHEN model_id like '%SM-F946%' THEN 'Galaxy Z Fold5'
	WHEN model_id like '%SM-F741%' THEN 'Galaxy Z Flip6'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold6'
	WHEN model_id like '%SM-F721%' THEN 'Galaxy Z Flip4'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold4'
	WHEN model_id like '%SM-S901%' THEN 'Galaxy S22'
	WHEN model_id like '%SM-S908%' THEN 'Galaxy S22 Ultra'
	WHEN model_id like '%SM-S906%' THEN 'Galaxy S22+'
	ELSE NULL END AS product
FROM 'bigdata-sa-data.not_ki'.'sa_sessions' a, unnest(hit_flow) b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and b.event_name in ('8305','8307','8308','8309','8310','8311','8351')
and mcc_country_code in ('IND')
);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_samsung_keyboard' as (
SELECT
'Samsung Keyboard' as app_name,
deviceid,
cyymmdd,
CASE
	WHEN model_id like "%SM-S921%" THEN 'Galaxy S24'
	WHEN model_id like '%SM-S928%' THEN 'Galaxy S24 Ultra'
	WHEN model_id like '%SM-S926%' THEN 'Galaxy S24+'
	WHEN model_id like '%SM-S911%' THEN 'Galaxy S23'
	WHEN model_id like '%SM-S918%' THEN 'Galaxy S23 Ultra'
	WHEN model_id like 'SSM-S916%' THEN 'Galaxy S23+'
	WHEN model_id like '%SM-F731%' THEN 'Galaxy Z Flip5'
	WHEN model_id like '%SM-F946%' THEN 'Galaxy Z Fold5'
	WHEN model_id like '%SM-F741%' THEN 'Galaxy Z Flip6'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold6'
	WHEN model_id like '%SM-F721%' THEN 'Galaxy Z Flip4'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold4'
	WHEN model_id like '%SM-S901%' THEN 'Galaxy S22'
	WHEN model_id like '%SM-S908%' THEN 'Galaxy S22 Ultra'
	WHEN model_id like '%SM-S906%' THEN 'Galaxy S22+'
	ELSE NULL END AS product
FROM 'bigdata-sa-data.hbd_ki'.'sa_sessions' a
JOIN UNNEST (hit_flow) AS b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and event_name in ('AIE0022' , 'AIE0023', 'AIE0033' ,'AIE0038')
and mcc_country_code in ('IND')
);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_circletosearch' as
(SELECT 'Circle To Search' as app_name,
deviceid,cyymmdd,
CASE
	WHEN model_id like "%SM-S921%" THEN 'Galaxy S24'
	WHEN model_id like '%SM-S928%' THEN 'Galaxy S24 Ultra'
	WHEN model_id like '%SM-S926%' THEN 'Galaxy S24+'
	WHEN model_id like '%SM-S911%' THEN 'Galaxy S23'
	WHEN model_id like '%SM-S918%' THEN 'Galaxy S23 Ultra'
	WHEN model_id like 'SSM-S916%' THEN 'Galaxy S23+'
	WHEN model_id like '%SM-F731%' THEN 'Galaxy Z Flip5'
	WHEN model_id like '%SM-F946%' THEN 'Galaxy Z Fold5'
	WHEN model_id like '%SM-F741%' THEN 'Galaxy Z Flip6'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold6'
	WHEN model_id like '%SM-F721%' THEN 'Galaxy Z Flip4'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold4'
	WHEN model_id like '%SM-S901%' THEN 'Galaxy S22'
	WHEN model_id like '%SM-S908%' THEN 'Galaxy S22 Ultra'
	WHEN model_id like '%SM-S906%' THEN 'Galaxy S22+'
	ELSE NULL END AS product
FROM 'bigdata-sa-data.sui_ki'.'sa_sessions' a
JOIN UNNEST (hit_flow) AS b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and event_name in ('749006') and mcc_country_code in ('IND')
);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_voicerecorder' AS
(SELECT 'Voice Recorder' as app_name,
deviceid, cyymmdd, 
CASE
	WHEN model_id like "%SM-S921%" THEN 'Galaxy S24'
	WHEN model_id like '%SM-S928%' THEN 'Galaxy S24 Ultra'
	WHEN model_id like '%SM-S926%' THEN 'Galaxy S24+'
	WHEN model_id like '%SM-S911%' THEN 'Galaxy S23'
	WHEN model_id like '%SM-S918%' THEN 'Galaxy S23 Ultra'
	WHEN model_id like 'SSM-S916%' THEN 'Galaxy S23+'
	WHEN model_id like '%SM-F731%' THEN 'Galaxy Z Flip5'
	WHEN model_id like '%SM-F946%' THEN 'Galaxy Z Fold5'
	WHEN model_id like '%SM-F741%' THEN 'Galaxy Z Flip6'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold6'
	WHEN model_id like '%SM-F721%' THEN 'Galaxy Z Flip4'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold4'
	WHEN model_id like '%SM-S901%' THEN 'Galaxy S22'
	WHEN model_id like '%SM-S908%' THEN 'Galaxy S22 Ultra'
	WHEN model_id like '%SM-S906%' THEN 'Galaxy S22+'
	ELSE NULL END AS product

FROM 'bigdata-sa-data.vrd_ki'.'sa_sessions' a
JOIN UNNEST (hit_flow) AS b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and event_name in ('3405','3408','3410','3104','3105','3402','3420','3404','3409')
and mcc_country_code in ('IND')
);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_video_player' as
(SELECT 'Video Player' as app_name,
deviceid,
cyymmdd,
CASE
	WHEN model_id like "%SM-S921%" THEN 'Galaxy S24'
	WHEN model_id like '%SM-S928%' THEN 'Galaxy S24 Ultra'
	WHEN model_id like '%SM-S926%' THEN 'Galaxy S24+'
	WHEN model_id like '%SM-S911%' THEN 'Galaxy S23'
	WHEN model_id like '%SM-S918%' THEN 'Galaxy S23 Ultra'
	WHEN model_id like 'SSM-S916%' THEN 'Galaxy S23+'
	WHEN model_id like '%SM-F731%' THEN 'Galaxy Z Flip5'
	WHEN model_id like '%SM-F946%' THEN 'Galaxy Z Fold5'
	WHEN model_id like '%SM-F741%' THEN 'Galaxy Z Flip6'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold6'
	WHEN model_id like '%SM-F721%' THEN 'Galaxy Z Flip4'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold4'
	WHEN model_id like '%SM-S901%' THEN 'Galaxy S22'
	WHEN model_id like '%SM-S908%' THEN 'Galaxy S22 Ultra'
	WHEN model_id like '%SM-S906%' THEN 'Galaxy S22+'
	ELSE NULL END AS product

FROM 'bigdata-sa-data.svp_ki'.'sa_sessions' a
JOIN UNNEST (hit_flow) AS b
WHERE cyymmd BETWEEN '2024-11-01' and '2025-02-01'
and b.event name in ('2210')
and mcc_country_code in ('IND')
);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_gallery' AS
(SELECT 'Gallery' as app_name,
deviceid, cyymmdd,
CASE
	WHEN model_id like "%SM-S921%" THEN 'Galaxy S24'
	WHEN model_id like '%SM-S928%' THEN 'Galaxy S24 Ultra'
	WHEN model_id like '%SM-S926%' THEN 'Galaxy S24+'
	WHEN model_id like '%SM-S911%' THEN 'Galaxy S23'
	WHEN model_id like '%SM-S918%' THEN 'Galaxy S23 Ultra'
	WHEN model_id like 'SSM-S916%' THEN 'Galaxy S23+'
	WHEN model_id like '%SM-F731%' THEN 'Galaxy Z Flip5'
	WHEN model_id like '%SM-F946%' THEN 'Galaxy Z Fold5'
	WHEN model_id like '%SM-F741%' THEN 'Galaxy Z Flip6'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold6'
	WHEN model_id like '%SM-F721%' THEN 'Galaxy Z Flip4'
	WHEN model_id like '%SM-F936%' THEN 'Galaxy Z Fold4'
	WHEN model_id like '%SM-S901%' THEN 'Galaxy S22'
	WHEN model_id like '%SM-S908%' THEN 'Galaxy S22 Ultra'
	WHEN model_id like '%SM-S906%' THEN 'Galaxy S22+'
	ELSE NULL END AS product

FROM 'bigdata-sa-data.glr_ki'.'sa_sessions' a
JOIN UNNEST (hit_flow) AS b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and event_name in ('4204','4801', '4802', '4804', '4805', '4806','4807','4808','4809','4810','4811','4812','4813','4814','4815','4816')
and mcc_country_code in ('IND')

);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_usage_summary' as (
SELECT product
, app_name
EXTRACT (YEAR from cyymmdd) || '-' || EXTRACT (MONTH from cyymmdd) as usage_date,
cyymmdd,
deviceid,
1 as usage_count
FROM 'bigdata-user.sample'.'query2_samsung_notes'
WHERE product IS NOT NULL
GROUP BY 1, 2, 3, 4, 5

UNION ALL

SELECT product
, app_name
EXTRACT (YEAR from cyymmdd) || '-' || EXTRACT (MONTH from cyymmdd) as usage_date,
cyymmdd,
deviceid,
1 as usage_count
FROM 'bigdata-user.sample'.'query2_samsung_keyboard'
WHERE product IS NOT NULL
GROUP BY 1, 2, 3, 4, 5

UNION ALL

SELECT product
, app_name
EXTRACT (YEAR from cyymmdd) || '-' || EXTRACT (MONTH from cyymmdd) as usage_date,
cyymmdd,
deviceid,
1 as usage_count
FROM
'bigdata-user.sample'.'query2_circletosearch'
WHERE product IS NOT NULL
GROUP BY 1, 2, 3, 4, 5


UNION ALL

SELECT product
, app_name
EXTRACT (YEAR from cyymmdd) || '-' || EXTRACT (MONTH from cyymmdd) as usage_date,
cyymmdd,
deviceid,
1 as usage_count
FROM
'bigdata-user.sample'.'query2_voicerecorder'
WHERE product IS NOT NULL
GROUP BY 1, 2, 3, 4, 5

UNION ALL

SELECT
SELECT product
, app_name
EXTRACT (YEAR from cyymmdd) || '-' || EXTRACT (MONTH from cyymmdd) as usage_date,
cyymmdd,
deviceid,
1 as usage_count
FROM
'bigdata-user.sample'.'query2_video_player'
WHERE product IS NOT NULL
GROUP BY 1,2,3,4,5

UNION ALL

SELECT product
, app_name
EXTRACT (YEAR from cyymmdd) || '-' || EXTRACT (MONTH from cyymmdd) as usage_date,
cyymmdd,
deviceid,
1 as usage_count
FROM
'bigdata-user.sample'.'query2_gallery'
WHERE product IS NOT NULL
GROUP BY 1,2,3,4,5
);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_AI_usage_bucketing'
AS
(SELECT
product , deviceid ,
round(sum(usage_count)/3)  as usage_count
, CASE WHEN round(sum(usage_count)/3) > 30 THEN 'AI Usage > 30 times a month'
       WHEN round(sum(usage_count)/3) > 20 and round(sum(usage_count)/3) <=30 THEN 'AI Usage > 20 times a month'
	   WHEN round(sum(usage_count)/3) > 15 and round(sum(usage_count)/3) <=20 THEN 'AI Usage > 15 times a month'
	   WHEN round(sum(usage_count)/3) > 10 and round(sum(usage_count)/3) <=15 THEN 'AI Usage > 10 times a month'
	   WHEN round(sum(usage_count)/3) > 5 and round(sum(usage_count)/3) <=10 THEN 'AI Usage > 5 times a month'
	   WHEN round(sum(usage_count)/3) > 1 and round(sum(usage_count)/3) <=5 THEN 'AI Usage > 1 times a month'
	   WHEN round(sum(usage_count)/3) <= 1 THEN 'AI Usage less than or equal to 1 time a month'
	   ELSE '#NA' END AS usage_bucket
	   
FROM 'bigdata-user.sample'.'query2_AI_usage_summary'
GROUP BY 1, 2
);

SELECT product, usage_bucket, count(usage_count)
FROM 'bigdata-user.sample'.'query2_AI_usage_bucketing'
WHERE usage_bucket!='#NA'
GROUP BY 1,2
