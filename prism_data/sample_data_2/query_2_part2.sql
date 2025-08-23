-- Part1 : Extracting the device ID of the device which has been upgraded from S22/S23/S24, fold 4/5/6 or flip 4/5/6 to S25 models
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_s23_guid' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%S23%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_s24_guid' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%S24%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_s22_guid' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%S22%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_fold_guid4' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%Fold%4%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_flip_guid4' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%Flip%4%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_fold_guid5' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%Fold%5%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_flip_guid5' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%Flip%5%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_fold_guid6' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%Fold%6%'
);
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_flip_guid6' as (
SELECT guid, marketing_name as previous_device
FROM 'bigdata-sa-data.bps_mart'.'dvc_mst_bas'
WHERE dvc_tp_nm = 'Smart Phone'
AND marketing_name LIKE '%Galaxy%Flip%6%'
);


CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_device_id' as 
( SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_s24_guid' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_s23_guid' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_s22_guid' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_fold_guid4' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_flip_guid4' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_fold_guid5' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_flip_guid5' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_fold_guid6' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
	UNION ALL
	SELECT DISTINCT dvc_seq, previous_device FROM 'bigdata-sa_data.bps_mart'.'dvc_mast_bas' a 
	INNER JOIN 'bigdata-user.sample'.'query2_flip_guid6' b 
	ON a.guid = b.guid
	WHERE marketing_name LIKE '%Galaxy%S25%'
	AND cnty_cd = 'IND'
	AND sell_out_dt BETWEEN '2025-02-01' AND '2025-03-31'
	
);

--Total number of devices which got upgrade to S25
CREATE OR REPLACE TABLE 'bigdata-user.sample'.'query2_total_upgrades' as 
( select previous_device,
count(dvc_seq) as count_devices
FROM 'bigdata-user.sample'.'query2_device_id'
group by 1
);