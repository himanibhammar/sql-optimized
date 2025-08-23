/*
Title - Smart Switch data
Purpose - to understand how many competition device has been converted to S24 Series, A Series & Fold/Flip 5
Region/Country - India
190/60079 30
Data Analysis Conditions -
Timeframe shall be July'23 to Jan'25.
Data receiving device series - S24 (Base, Plus, Ultra, FE), Fold 5, Flip 5, A55, A35, A15
Data sending device series - Samsung + Competition

Data Format
Month| Old Devicel New Device | Count
event_ name
2061 - Connect
1084 - connected device name
2080- Galaxy/Android
2002 - Send data
2003 - Recieve data
*/

CREATE OR REPLACE TABLE 'bigdata-user'.sample.query_1_model AS
	SELECT dvc_gp_nm, dvc_modl_id,
	FROM 'bigdata-platform-data'.bso_948_mart.dvc_gp_bas
	WHERE lower (dvc_tp_nm) in ('smart phone', 'tablet')
	;
DECLARE start_date DATE DEFAULT '2023-07-01';
DECLARE end_date DATE DEFAULI '2025-01-31';

CREATE OR REPLACE TABLE 'bigdata-user'.sample.query_1_base AS
SELECT a.model id,
b.dvc_modl_id,
b.dvc gp nm as reciving_model_name, s.value as sending_model_name_raw,
IFNULL (c.dvc_gp_nm, s.value) AS sending model name,
a. deviceid, yymmddcrt,
FORMAT_DATE('%Y-%m', yymmddcrt) AS yyyy_mm
FROM 'bigdata-sa-data.ssm_411'.'sa_log_behavior_399' a, UNNEST (a.custom_dimension) s
Left Join 'bigdata-user'.sample.query_1_model b on a.model_id - b.dvc_modl_id
Left Join 'bigdata-user'.sample.query_1_model c on s.value = c.dvc_modl_id
where yymmddcrt BETWEEN start_date and end_date
and country_code = 'IND'
and event_name in ('1084') --- connected device name event 
and lower (b.dvc_gp_nm) like any ('%fold 5', '%flip 5', '%s24%', '%a55%','%a35%','%a15%')


select yyyy_mm,sending_model_name,reciving_model_name, count(distinct deviceid)
from 'bigdata-user'.sample.query_1_base
group by 1,2,3
order by 4 desc