CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_partl' as (
SELECT
product
, usage_bucket
, count (usage_count) as usage_count
FROM 'bigdata-user.sample'.'query2_AI_usage_bucketing'
WHERE usage_bucket != '#NA'
GROUP BY 1, 2
);

--Base data with device id and their usage
SELECT *
FROM 'bigdata-user.sample'.'query2_AI_usage_bucketing'
WHERE usage_bucket != '#NA'

-- Extract the GUID's for these devices
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_device_id_extract' as (
SELECT
a. product
, a. deviceid as olddeviceid , 
a. usage_count , a.usage_bucket ,
 b.guid
FROM 'bigdata-user.sample'.'query2_AI_usage_bucketing' a 
INNER JOIN 'bigdata-sa-data.ags'.'lnk_id_master' b
ON a.deviceid = b.sa_id
);

--Check if the device is upgraded to s25 or not
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_base' as
(SELECT a.*
, b.marketing_name as newdevice
FROM 'bigdata-user.sample'.'query2_device_id_extract' a
INNER JOIN 'bigdata-sa-data.bps_mart'.'dvc_mst_bas' b
ON a.guid = b.guid
AND b.marketing_name LIKE '%Galaxy%S25%'
AND b.cnty_cd = 'IND'
--AND b.sell_out_dt BETWEEN '2025-01-01' and '2025-03-31'
);

CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_results' as (
SELECT
product
, product ||" to " || newdevice ||" upgraded " as product_upgrade
, usage_bucket
, count(usage_count) as usage_count
FROM 'bigdata-user.sample'.'query2_base'
WHERE usage_bucket!='#NA'
GROUP BY 1, 2, 3
);