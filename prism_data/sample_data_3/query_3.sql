CREATE OR REPLACE TABLE bigdata-user.sample.query3_base AS (
select
'Samsung Notes' as app_name, deviceid,
CASE
	WHEN event name='8305' THEN 'Note Assist'
	WHEN event_name='8307' THEN 'Summarize'
	WHEN event name='8308' THEN 'Correct Spelling'
	WHEN event name='8309' THEN 'Translate'
	WHEN event name='8310' THEN 'Auto Format Headers and bullets'
	WHEN event name= '8311' THEN 'Auto Format Meeting Notes'
	WHEN event name='8351' THEN 'Generate Cover'
	ELSE NULL END AS feature,

CASE
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A6s'
	WHEN model_id LIKE '%SM-A125%' THEN 'Galaxy Al2'
	WHEN model_id LIKE '%SM A426%' THEN 'Galaxy A42 5G'
	WHEN model_id LIKE '%SM-A405%' THEN 'Galaxy A40'
	WHEN model_id LIKE '%SM-A600%' THEN 'Galaxy A6'
	WHEN model_id LIKE '%SM-A217%' THEN 'Galaxy A21s'
	WHEN model_id LIKE '%SM-A705%' THEN 'Galaxy A70'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7'
	WHEN model_id LIKE '%SM-A606%' THEN 'Galaxy A60'
	WHEN model_id LIKE '%SM-A505%' THEN 'Galaxy A50'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8'
	WHEN model_id LIKE '%SM-A507%' THEN 'Galaxy 50s'
	WHEN model_id LIKE '%SM-A205%' THEN 'Galaxy A20'
	WHEN model_id LIKE '%SM-A315%' THEN 'Galaxy A31'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 (2018)'
	WHEN model_id LIKE '%SM-A202%' THEN 'Galaxy A20e'
	WHEN mode1_id LIKE '%SM-A407%' THEN 'Galaxy A40s'
	WHEN model_id LIKE '%SM-A415%' THEN 'Galaxy A41'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 Pro'
	WHEN model_id LIKE '%SM-A805%' THEN 'Galaxy A80'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7 (2018)'
	WHEN model_id LIKE '%SM-A305%' THEN 'Galaxy A30'
	WHEN model_id LIKE '%SM-A115%' THEN 'Galaxy A11'
	WHEN model_id LIKE '%SM-A720%' THEN 'Galaxy A7 (2017)'
	WHEN model_id LIKE '%SM-A520%' THEN 'Galaxy A5 (2017)'
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A9 Star'
	WHEN model_id LIKE '%SM-A516%' THEN 'Galaxy A51 5G'
	WHEN model_id LIKE '%SM-A605%' THEN 'Galaxy A6 Plus'
	WHEN model_id LIKE '%SM-A102%' THEN 'Galaxy A10e'
	WHEN model_id LIKE '%SM-A730%' THEN 'Galaxy A8 Plus (2018)'
	WHEN model_id LIKE '%SM-A307%' THEN 'Galaxy A30s'
	WHEN model_id LIKE '%SM-A320%' THEN 'Galaxy A3 (2017)'
	WHEN model_id LIKE '%SM-A015%' THEN 'Galaxy A01'
	WHEN model_id LIKE '%SM-A500%' THEN 'Galaxy A5'
	WHEN model_id LIKE '%SM-A013%' THEN 'Galaxy A01 Core'
	WHEN model_id LIKE '%SM-A707%' THEN 'Galaxy A70s'
	WHEN model_id LIKE '%SM-A207%' THEN 'Galaxy A20s'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8 (2018)'
	WHEN model_id LIKE '%SM-A908%' THEN 'Galaxy A90 5G'
	WHEN model_id LIKE '%SM-A716%' THEN 'Galaxy A71 5G'
	WHEN model_id LIKE '%SM-A515%' THEN 'Galaxy A51'
	WHEN model_id LIKE '%SM-A715%' THEN 'Galaxy A71'
	WHEN model_id LIKE '%SM-A310%' THEN 'Galaxy A3'
	WHEN model_id LIKE '%SM-G887%' THEN 'Galaxy A9'
	WHEN model_id LIKE '%SM-A105%' THEN 'Galaxy A2 Core'
	WHEN model_id LIKE '%SM-A107%' THEN 'Galaxy A10s'
	WHEN model_id LIKE '%SM-A025%' THEN 'Galaxy A02s'
	WHEN model_id LIKE '%SM-AA526%' THEN 'Galaxy A52 5G'
	WHEN model_Id LIKE '%SM-A525%' THEN 'Galaxy A52'
	
	ELSE NULL END AS product,
cyymmdd as date
from 'bigdata-sa-data.not_ki'.'sa_sessions' a, unnest (hit_flow) b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and b.event_name in ('8305', '8307', '8308', '8309','8310','8311','8351')

union all

SELECT
'Samsung Keyboard' as app_name, deviceid,
CASE
	WHEN event_name in ('AIE0022') then 'Keyboard Writing Style'
	WHEN event_name in ('AIE0023') then 'Keyboard Spelling Grammar'
	WHEN event_name in ('AIE0033') then 'Keyboard ChatTranslate'
	WHEN event name in ('AIE0038') then 'Keyboard ChatAutoTranslate'
	ELSE NULL END AS feature,
CASE
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A6s'
	WHEN model_id LIKE '%SM-A125%' THEN 'Galaxy Al2'
	WHEN model_id LIKE '%SM A426%' THEN 'Galaxy A42 5G'
	WHEN model_id LIKE '%SM-A405%' THEN 'Galaxy A40'
	WHEN model_id LIKE '%SM-A600%' THEN 'Galaxy A6'
	WHEN model_id LIKE '%SM-A217%' THEN 'Galaxy A21s'
	WHEN model_id LIKE '%SM-A705%' THEN 'Galaxy A70'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7'
	WHEN model_id LIKE '%SM-A606%' THEN 'Galaxy A60'
	WHEN model_id LIKE '%SM-A505%' THEN 'Galaxy A50'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8'
	WHEN model_id LIKE '%SM-A507%' THEN 'Galaxy 50s'
	WHEN model_id LIKE '%SM-A205%' THEN 'Galaxy A20'
	WHEN model_id LIKE '%SM-A315%' THEN 'Galaxy A31'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 (2018)'
	WHEN model_id LIKE '%SM-A202%' THEN 'Galaxy A20e'
	WHEN mode1_id LIKE '%SM-A407%' THEN 'Galaxy A40s'
	WHEN model_id LIKE '%SM-A415%' THEN 'Galaxy A41'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 Pro'
	WHEN model_id LIKE '%SM-A805%' THEN 'Galaxy A80'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7 (2018)'
	WHEN model_id LIKE '%SM-A305%' THEN 'Galaxy A30'
	WHEN model_id LIKE '%SM-A115%' THEN 'Galaxy A11'
	WHEN model_id LIKE '%SM-A720%' THEN 'Galaxy A7 (2017)'
	WHEN model_id LIKE '%SM-A520%' THEN 'Galaxy A5 (2017)'
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A9 Star'
	WHEN model_id LIKE '%SM-A516%' THEN 'Galaxy A51 5G'
	WHEN model_id LIKE '%SM-A605%' THEN 'Galaxy A6 Plus'
	WHEN model_id LIKE '%SM-A102%' THEN 'Galaxy A10e'
	WHEN model_id LIKE '%SM-A730%' THEN 'Galaxy A8 Plus (2018)'
	WHEN model_id LIKE '%SM-A307%' THEN 'Galaxy A30s'
	WHEN model_id LIKE '%SM-A320%' THEN 'Galaxy A3 (2017)'
	WHEN model_id LIKE '%SM-A015%' THEN 'Galaxy A01'
	WHEN model_id LIKE '%SM-A500%' THEN 'Galaxy A5'
	WHEN model_id LIKE '%SM-A013%' THEN 'Galaxy A01 Core'
	WHEN model_id LIKE '%SM-A707%' THEN 'Galaxy A70s'
	WHEN model_id LIKE '%SM-A207%' THEN 'Galaxy A20s'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8 (2018)'
	WHEN model_id LIKE '%SM-A908%' THEN 'Galaxy A90 5G'
	WHEN model_id LIKE '%SM-A716%' THEN 'Galaxy A71 5G'
	WHEN model_id LIKE '%SM-A515%' THEN 'Galaxy A51'
	WHEN model_id LIKE '%SM-A715%' THEN 'Galaxy A71'
	WHEN model_id LIKE '%SM-A310%' THEN 'Galaxy A3'
	WHEN model_id LIKE '%SM-G887%' THEN 'Galaxy A9'
	WHEN model_id LIKE '%SM-A105%' THEN 'Galaxy A2 Core'
	WHEN model_id LIKE '%SM-A107%' THEN 'Galaxy A10s'
	WHEN model_id LIKE '%SM-A025%' THEN 'Galaxy A02s'
	WHEN model_id LIKE '%SM-AA526%' THEN 'Galaxy A52 5G'
	WHEN model_Id LIKE '%SM-A525%' THEN 'Galaxy A52'
	
	ELSE NULL END AS product,
cyymmdd as date
FROM 'bigdata-sa-data.hbd_ki'.'sa_sessions' a
JOIN UNNEST (hit_flow) AS b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01' and event_name in ('AIE0022', 'AIE0023','AIE0033', 'AIE0038')

UNION ALL

select
'CircletoSearch' as app_name,
deviceid, 
CASE
	WHEN event_name in ('749006') then 'Circle To Search'
	ELSE NULL END AS feature,
CASE
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A6s'
	WHEN model_id LIKE '%SM-A125%' THEN 'Galaxy Al2'
	WHEN model_id LIKE '%SM A426%' THEN 'Galaxy A42 5G'
	WHEN model_id LIKE '%SM-A405%' THEN 'Galaxy A40'
	WHEN model_id LIKE '%SM-A600%' THEN 'Galaxy A6'
	WHEN model_id LIKE '%SM-A217%' THEN 'Galaxy A21s'
	WHEN model_id LIKE '%SM-A705%' THEN 'Galaxy A70'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7'
	WHEN model_id LIKE '%SM-A606%' THEN 'Galaxy A60'
	WHEN model_id LIKE '%SM-A505%' THEN 'Galaxy A50'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8'
	WHEN model_id LIKE '%SM-A507%' THEN 'Galaxy 50s'
	WHEN model_id LIKE '%SM-A205%' THEN 'Galaxy A20'
	WHEN model_id LIKE '%SM-A315%' THEN 'Galaxy A31'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 (2018)'
	WHEN model_id LIKE '%SM-A202%' THEN 'Galaxy A20e'
	WHEN mode1_id LIKE '%SM-A407%' THEN 'Galaxy A40s'
	WHEN model_id LIKE '%SM-A415%' THEN 'Galaxy A41'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 Pro'
	WHEN model_id LIKE '%SM-A805%' THEN 'Galaxy A80'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7 (2018)'
	WHEN model_id LIKE '%SM-A305%' THEN 'Galaxy A30'
	WHEN model_id LIKE '%SM-A115%' THEN 'Galaxy A11'
	WHEN model_id LIKE '%SM-A720%' THEN 'Galaxy A7 (2017)'
	WHEN model_id LIKE '%SM-A520%' THEN 'Galaxy A5 (2017)'
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A9 Star'
	WHEN model_id LIKE '%SM-A516%' THEN 'Galaxy A51 5G'
	WHEN model_id LIKE '%SM-A605%' THEN 'Galaxy A6 Plus'
	WHEN model_id LIKE '%SM-A102%' THEN 'Galaxy A10e'
	WHEN model_id LIKE '%SM-A730%' THEN 'Galaxy A8 Plus (2018)'
	WHEN model_id LIKE '%SM-A307%' THEN 'Galaxy A30s'
	WHEN model_id LIKE '%SM-A320%' THEN 'Galaxy A3 (2017)'
	WHEN model_id LIKE '%SM-A015%' THEN 'Galaxy A01'
	WHEN model_id LIKE '%SM-A500%' THEN 'Galaxy A5'
	WHEN model_id LIKE '%SM-A013%' THEN 'Galaxy A01 Core'
	WHEN model_id LIKE '%SM-A707%' THEN 'Galaxy A70s'
	WHEN model_id LIKE '%SM-A207%' THEN 'Galaxy A20s'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8 (2018)'
	WHEN model_id LIKE '%SM-A908%' THEN 'Galaxy A90 5G'
	WHEN model_id LIKE '%SM-A716%' THEN 'Galaxy A71 5G'
	WHEN model_id LIKE '%SM-A515%' THEN 'Galaxy A51'
	WHEN model_id LIKE '%SM-A715%' THEN 'Galaxy A71'
	WHEN model_id LIKE '%SM-A310%' THEN 'Galaxy A3'
	WHEN model_id LIKE '%SM-G887%' THEN 'Galaxy A9'
	WHEN model_id LIKE '%SM-A105%' THEN 'Galaxy A2 Core'
	WHEN model_id LIKE '%SM-A107%' THEN 'Galaxy A10s'
	WHEN model_id LIKE '%SM-A025%' THEN 'Galaxy A02s'
	WHEN model_id LIKE '%SM-AA526%' THEN 'Galaxy A52 5G'
	WHEN model_Id LIKE '%SM-A525%' THEN 'Galaxy A52'
	
	ELSE NULL END AS product,
cyymmdd as date
from 'bigdata-sa-data.sui_ki'.'sa_sessions' a
JOIN UNNEST (hit_flow) AS b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and event_name in ('749006')

union all

select
'Voice Recorder' as app name, deviceid,
CASE
	WHEN event_name in ('3405') then 'Transcribe Playback'
	WHEN event_name in ('3408') then 'Transcribe Playback After Select Language'
	WHEN event_name in ('3410') then 'Transcribe Again Playback'
	WHEN event_name in ('3104') then 'Transcribe List Seletion Mode'
	WHEN event_name in ('3105') then 'Transcribe Again Playback List Seletion Mode'
	WHEN event_name in ('3402') then 'Summary'
	WHEN event_name in ('3420') then 'Summary Again'
	WHEN event_name in ('3404') then 'Transcript Translate'
	WHEN event_name in ('3709') then 'Summary Translate'
	ELSE NULL END AS feature,
CASE
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A6s'
	WHEN model_id LIKE '%SM-A125%' THEN 'Galaxy Al2'
	WHEN model_id LIKE '%SM A426%' THEN 'Galaxy A42 5G'
	WHEN model_id LIKE '%SM-A405%' THEN 'Galaxy A40'
	WHEN model_id LIKE '%SM-A600%' THEN 'Galaxy A6'
	WHEN model_id LIKE '%SM-A217%' THEN 'Galaxy A21s'
	WHEN model_id LIKE '%SM-A705%' THEN 'Galaxy A70'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7'
	WHEN model_id LIKE '%SM-A606%' THEN 'Galaxy A60'
	WHEN model_id LIKE '%SM-A505%' THEN 'Galaxy A50'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8'
	WHEN model_id LIKE '%SM-A507%' THEN 'Galaxy 50s'
	WHEN model_id LIKE '%SM-A205%' THEN 'Galaxy A20'
	WHEN model_id LIKE '%SM-A315%' THEN 'Galaxy A31'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 (2018)'
	WHEN model_id LIKE '%SM-A202%' THEN 'Galaxy A20e'
	WHEN mode1_id LIKE '%SM-A407%' THEN 'Galaxy A40s'
	WHEN model_id LIKE '%SM-A415%' THEN 'Galaxy A41'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 Pro'
	WHEN model_id LIKE '%SM-A805%' THEN 'Galaxy A80'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7 (2018)'
	WHEN model_id LIKE '%SM-A305%' THEN 'Galaxy A30'
	WHEN model_id LIKE '%SM-A115%' THEN 'Galaxy A11'
	WHEN model_id LIKE '%SM-A720%' THEN 'Galaxy A7 (2017)'
	WHEN model_id LIKE '%SM-A520%' THEN 'Galaxy A5 (2017)'
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A9 Star'
	WHEN model_id LIKE '%SM-A516%' THEN 'Galaxy A51 5G'
	WHEN model_id LIKE '%SM-A605%' THEN 'Galaxy A6 Plus'
	WHEN model_id LIKE '%SM-A102%' THEN 'Galaxy A10e'
	WHEN model_id LIKE '%SM-A730%' THEN 'Galaxy A8 Plus (2018)'
	WHEN model_id LIKE '%SM-A307%' THEN 'Galaxy A30s'
	WHEN model_id LIKE '%SM-A320%' THEN 'Galaxy A3 (2017)'
	WHEN model_id LIKE '%SM-A015%' THEN 'Galaxy A01'
	WHEN model_id LIKE '%SM-A500%' THEN 'Galaxy A5'
	WHEN model_id LIKE '%SM-A013%' THEN 'Galaxy A01 Core'
	WHEN model_id LIKE '%SM-A707%' THEN 'Galaxy A70s'
	WHEN model_id LIKE '%SM-A207%' THEN 'Galaxy A20s'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8 (2018)'
	WHEN model_id LIKE '%SM-A908%' THEN 'Galaxy A90 5G'
	WHEN model_id LIKE '%SM-A716%' THEN 'Galaxy A71 5G'
	WHEN model_id LIKE '%SM-A515%' THEN 'Galaxy A51'
	WHEN model_id LIKE '%SM-A715%' THEN 'Galaxy A71'
	WHEN model_id LIKE '%SM-A310%' THEN 'Galaxy A3'
	WHEN model_id LIKE '%SM-G887%' THEN 'Galaxy A9'
	WHEN model_id LIKE '%SM-A105%' THEN 'Galaxy A2 Core'
	WHEN model_id LIKE '%SM-A107%' THEN 'Galaxy A10s'
	WHEN model_id LIKE '%SM-A025%' THEN 'Galaxy A02s'
	WHEN model_id LIKE '%SM-AA526%' THEN 'Galaxy A52 5G'
	WHEN model_Id LIKE '%SM-A525%' THEN 'Galaxy A52'
	ELSE NULL END AS product, cyymmdd as date
from bigdata-sa-data.vrd_ki.sa_sessions a ,unnest(hit_flow) b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and b.event_name in('3405',' 3408','3410', '3104', '3105', '3402', '3420', '3404','3409')

union all

select
'Video Player' as app name, deviceid,
CASE
 WHEN event_name in ('2210') then 'Video Player Instant Slow Motion'
	ELSE NULL END AS feature,
CASE
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A6s'
	WHEN model_id LIKE '%SM-A125%' THEN 'Galaxy Al2'
	WHEN model_id LIKE '%SM A426%' THEN 'Galaxy A42 5G'
	WHEN model_id LIKE '%SM-A405%' THEN 'Galaxy A40'
	WHEN model_id LIKE '%SM-A600%' THEN 'Galaxy A6'
	WHEN model_id LIKE '%SM-A217%' THEN 'Galaxy A21s'
	WHEN model_id LIKE '%SM-A705%' THEN 'Galaxy A70'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7'
	WHEN model_id LIKE '%SM-A606%' THEN 'Galaxy A60'
	WHEN model_id LIKE '%SM-A505%' THEN 'Galaxy A50'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8'
	WHEN model_id LIKE '%SM-A507%' THEN 'Galaxy 50s'
	WHEN model_id LIKE '%SM-A205%' THEN 'Galaxy A20'
	WHEN model_id LIKE '%SM-A315%' THEN 'Galaxy A31'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 (2018)'
	WHEN model_id LIKE '%SM-A202%' THEN 'Galaxy A20e'
	WHEN mode1_id LIKE '%SM-A407%' THEN 'Galaxy A40s'
	WHEN model_id LIKE '%SM-A415%' THEN 'Galaxy A41'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 Pro'
	WHEN model_id LIKE '%SM-A805%' THEN 'Galaxy A80'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7 (2018)'
	WHEN model_id LIKE '%SM-A305%' THEN 'Galaxy A30'
	WHEN model_id LIKE '%SM-A115%' THEN 'Galaxy A11'
	WHEN model_id LIKE '%SM-A720%' THEN 'Galaxy A7 (2017)'
	WHEN model_id LIKE '%SM-A520%' THEN 'Galaxy A5 (2017)'
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A9 Star'
	WHEN model_id LIKE '%SM-A516%' THEN 'Galaxy A51 5G'
	WHEN model_id LIKE '%SM-A605%' THEN 'Galaxy A6 Plus'
	WHEN model_id LIKE '%SM-A102%' THEN 'Galaxy A10e'
	WHEN model_id LIKE '%SM-A730%' THEN 'Galaxy A8 Plus (2018)'
	WHEN model_id LIKE '%SM-A307%' THEN 'Galaxy A30s'
	WHEN model_id LIKE '%SM-A320%' THEN 'Galaxy A3 (2017)'
	WHEN model_id LIKE '%SM-A015%' THEN 'Galaxy A01'
	WHEN model_id LIKE '%SM-A500%' THEN 'Galaxy A5'
	WHEN model_id LIKE '%SM-A013%' THEN 'Galaxy A01 Core'
	WHEN model_id LIKE '%SM-A707%' THEN 'Galaxy A70s'
	WHEN model_id LIKE '%SM-A207%' THEN 'Galaxy A20s'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8 (2018)'
	WHEN model_id LIKE '%SM-A908%' THEN 'Galaxy A90 5G'
	WHEN model_id LIKE '%SM-A716%' THEN 'Galaxy A71 5G'
	WHEN model_id LIKE '%SM-A515%' THEN 'Galaxy A51'
	WHEN model_id LIKE '%SM-A715%' THEN 'Galaxy A71'
	WHEN model_id LIKE '%SM-A310%' THEN 'Galaxy A3'
	WHEN model_id LIKE '%SM-G887%' THEN 'Galaxy A9'
	WHEN model_id LIKE '%SM-A105%' THEN 'Galaxy A2 Core'
	WHEN model_id LIKE '%SM-A107%' THEN 'Galaxy A10s'
	WHEN model_id LIKE '%SM-A025%' THEN 'Galaxy A02s'
	WHEN model_id LIKE '%SM-AA526%' THEN 'Galaxy A52 5G'
	WHEN model_Id LIKE '%SM-A525%' THEN 'Galaxy A52'
	
	ELSE NULL END AS product, cymmdd as date
from 'bigdata-sa-data.svp_ki'.'sa_sessions' a , unnest (hit_flow) b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and b.event_name in ('2210')

UNION ALL

select 'Gallery' as app_name,
deviceid,
CASE
	WHEN event_name in ('4204') then 'Gallery Instant Slow Motion'
	WHEN event_name in ('4801') then 'Remaster'
	WHEN event_name in ('4802') then 'Background Blur'
	WHEN event_name in ('4804') then 'Long Exposure (Motion)'
	WHEN event_name in ('4805') then '24 Hr Time Lapse'
	WHEN event_name in ('4806') then 'Background Effect'
	WHEN event_name in ('4807') then 'Remaster GIF'
    WHEN event_name in ('4808') then 'Highlights'
	WHEN event_name in ('4809') then 'Star Trails'
	WHEN event name in ('4810') then 'Long Exposure (Video)'
	WHEN event_name in ('4811') then 'Super Slow Motion'
	WHEN event_name in ('4812') then 'Erase Shadows'
	WHEN event_name in ('4813') then 'Erase Reflections'
	WHEN event_name in ('4814') then 'Remove Moire'
	WHEN event_name in ('4815') then 'Colorize'
	WHEN event_name in ('4816') then 'Live Effect'
	ELSE NULL END AS feature,
CASE
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A6s'
	WHEN model_id LIKE '%SM-A125%' THEN 'Galaxy Al2'
	WHEN model_id LIKE '%SM A426%' THEN 'Galaxy A42 5G'
	WHEN model_id LIKE '%SM-A405%' THEN 'Galaxy A40'
	WHEN model_id LIKE '%SM-A600%' THEN 'Galaxy A6'
	WHEN model_id LIKE '%SM-A217%' THEN 'Galaxy A21s'
	WHEN model_id LIKE '%SM-A705%' THEN 'Galaxy A70'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7'
	WHEN model_id LIKE '%SM-A606%' THEN 'Galaxy A60'
	WHEN model_id LIKE '%SM-A505%' THEN 'Galaxy A50'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8'
	WHEN model_id LIKE '%SM-A507%' THEN 'Galaxy 50s'
	WHEN model_id LIKE '%SM-A205%' THEN 'Galaxy A20'
	WHEN model_id LIKE '%SM-A315%' THEN 'Galaxy A31'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 (2018)'
	WHEN model_id LIKE '%SM-A202%' THEN 'Galaxy A20e'
	WHEN mode1_id LIKE '%SM-A407%' THEN 'Galaxy A40s'
	WHEN model_id LIKE '%SM-A415%' THEN 'Galaxy A41'
	WHEN model_id LIKE '%SM-A920%' THEN 'Galaxy A9 Pro'
	WHEN model_id LIKE '%SM-A805%' THEN 'Galaxy A80'
	WHEN model_id LIKE '%SM-A750%' THEN 'Galaxy A7 (2018)'
	WHEN model_id LIKE '%SM-A305%' THEN 'Galaxy A30'
	WHEN model_id LIKE '%SM-A115%' THEN 'Galaxy A11'
	WHEN model_id LIKE '%SM-A720%' THEN 'Galaxy A7 (2017)'
	WHEN model_id LIKE '%SM-A520%' THEN 'Galaxy A5 (2017)'
	WHEN model_id LIKE '%SM-G885%' THEN 'Galaxy A9 Star'
	WHEN model_id LIKE '%SM-A516%' THEN 'Galaxy A51 5G'
	WHEN model_id LIKE '%SM-A605%' THEN 'Galaxy A6 Plus'
	WHEN model_id LIKE '%SM-A102%' THEN 'Galaxy A10e'
	WHEN model_id LIKE '%SM-A730%' THEN 'Galaxy A8 Plus (2018)'
	WHEN model_id LIKE '%SM-A307%' THEN 'Galaxy A30s'
	WHEN model_id LIKE '%SM-A320%' THEN 'Galaxy A3 (2017)'
	WHEN model_id LIKE '%SM-A015%' THEN 'Galaxy A01'
	WHEN model_id LIKE '%SM-A500%' THEN 'Galaxy A5'
	WHEN model_id LIKE '%SM-A013%' THEN 'Galaxy A01 Core'
	WHEN model_id LIKE '%SM-A707%' THEN 'Galaxy A70s'
	WHEN model_id LIKE '%SM-A207%' THEN 'Galaxy A20s'
	WHEN model_id LIKE '%SM-A530%' THEN 'Galaxy A8 (2018)'
	WHEN model_id LIKE '%SM-A908%' THEN 'Galaxy A90 5G'
	WHEN model_id LIKE '%SM-A716%' THEN 'Galaxy A71 5G'
	WHEN model_id LIKE '%SM-A515%' THEN 'Galaxy A51'
	WHEN model_id LIKE '%SM-A715%' THEN 'Galaxy A71'
	WHEN model_id LIKE '%SM-A310%' THEN 'Galaxy A3'
	WHEN model_id LIKE '%SM-G887%' THEN 'Galaxy A9'
	WHEN model_id LIKE '%SM-A105%' THEN 'Galaxy A2 Core'
	WHEN model_id LIKE '%SM-A107%' THEN 'Galaxy A10s'
	WHEN model_id LIKE '%SM-A025%' THEN 'Galaxy A02s'
	WHEN model_id LIKE '%SM-AA526%' THEN 'Galaxy A52 5G'
	WHEN model_Id LIKE '%SM-A525%' THEN 'Galaxy A52'
	
	ELSE NULL END AS product,
cyymmdd as date
from bigdata-sa-data.glr_ki.sa_sessions a , unnest (hit_flow) b
WHERE cyymmdd BETWEEN '2024-11-01' and '2025-02-01'
and event_name in ('4204', '4801','4802','4804','4805','4806','4807', '4808',
'4809','4810', '4811', '4812','4813','4814','4815', '4816')

);

CREATE OR REPLACE TABLE bigdata-user.sample.query3_result AS 
SELECT app_name, feature, product,
count(*) as event_count, count (DISTINCT deviceid) as active_devices
FROM(
select
a.app_name, a.feature, a.product, a.deviceid, a.date
from bigdata-user.sample.query3_base a
where product is not NULL and feature is not NULL
)
group by 1,2,3


select * from bigdata-user.sample.query3_result