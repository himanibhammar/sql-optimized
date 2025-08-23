----------------------guest user samsung.com-------------------------

WITH t1 AS (
SELECT
	mcvisid,
	post_prop70, 
	post_evar64, 
	post_evar31, 
	prop10,
	EXTRACT(month FROM p_yyyymndd) AS month, 
	geo_country AS country
	FROM
	bigdata-sa-data.visit.web_data
	WHERE
	p_yyyymmdd BETWEEN '2025-01-01' AND '2025-03-31'
	AND
	geo_country IN ('gbr', 'ind', 'usa')
),

t2 AS (
SELECT DISTINCT
	month, country,
	'samsung.com' AS platform,
	COUNT(DISTINCT mcvisid) AS guest_user_count
	FROM t1
	WHERE post_evar64 IS NULL AND post_prop70 IN ('mobileweb, web')
	GROUP BY 1, 2
),
t3 AS (
SELECT DISTINCT
	month, 
	country,
	'samsung.com' AS platform,
	COUNT(DISTINCT mcvisid) AS total_user_count
	FROM t1
	WHERE post_prop70 IN ('mobileweb', 'web')
	GROUP BY 1, 2
)
	
SELECT
	t2.month, t2.country,
	"samsung.com" as platform,
	ROUND ( (t2.guest_user_count * 100.0 / t3.total user_count), 2) AS percentage_guest_users
	FROM t2
	JOIN t3 ON t2.month = t3.month AND t2.country = t3.country
	ORDER by 1,2,3
	
-----------------------logged in users s.com---------------------------------------------
WITH t1 AS (
SELECT
	mcvisid,
	post_prop70, post_evar64, post_evar31, prop10,
	EXTRACT(month FROM p_yymmdd) AS month, geo_country AS country
	bigdata-sa-data.visit.web_data
	WHERE p_yyyymmdd BETWEEN '2025-01-01' AND '2025-03-31'
	geo_country IN ('gbr', 'ind', 'usa')
t2 AS (
SELECT DISTINCT
	month,
	country,
	'samsung.com' AS platform, 
	COUNT(DISTINCT mcvisid) AS loggedin_user_count
	FROM t1
	WHERE
	post_evar64 IS NOT NULL
	AND
	post_prop70 IN ('mobileweb', 'web')
	GROUP BY 1, 2
),	
_
t3 AS (
SELECT DISTINCT
	month,country,
	'samsung.com' AS platform,
	COUNT(DISTINCT mcvisid) AS total_user_count
	FROM t1
	WHERE post_prop7O IN ('mobileweb', 'web')
	GROUP BY 1, 2
)	
SELECT
	t2.month, t2. country,
	'samsung.com' AS platform,
	FROM t2
	ROUND ( (t2.loggedin_user_count * 100.0 / t3. total user_count), 2) AS percentage_quest_users
	JOIN
	t3 ON t2.month = t3.month AND t2.country - t3.country
	ORDER by 1,2
	
	
--------------------shop app guest users--------------------------------

WITH t1 AS (
SELECT
	mcvisid,
	post_prop70, post_evar64, post_evar31, prop10,
	EXTRACT(month FROM p_yyyymmdd) AS month, geo_country As country
	FROM bigdata-sa-data.visit.web_data
	WHERE p_yyyymmdd BEIWEEN '2025-01-01' AND '2025-03-31'
	AND
	geo_country IN ('gbr', 'ind', 'usa')
),	
t2 AS (
SELECT DISTINCT
	month, country,
	'shop app' AS platform,
	COUNT(DISTINCT mcvisid)
	FROM t1
	As guest_user_count
	WHERE post_evar64 IS NULL
	AND post_prop70 IN ('app:samsung sec ios', 'app:samsung sec', 'app')
	GROUP BY 1, 2
	
),	
t3 AS
(SELECT DISTINCT
	month, country,
	'shop app' AS platform,
	COUNT(DISTINCT mcvisid) AS total user count
	FROM t1
	WHERE post_prop7Õ IN ('app:samsung sec ios', 'app:samsung sec','app')
	GROUP BY 1
)	
SELECT
t2.month, t2.country,
'shop app' AS platform,
ROUND ( (t2.guest_user_count * 100.0 / t3.total_user_count) , 2) AS percentage_guest_users
JOIN t3 ON t2.month = t3.month AND t2.country = t3.country
ORDER by 1,2,3

------------------------shop app logged in users-------------------------------------
_WITH t1 AS (
SELECT
	mcvisid,
	post_prop70, 
	post_evar64, 
	post_evar31, prop10,
	EXTRACT(month FROM p_yyyymndd) AS month,
	country AS country
	FROM bigdata-sa-data.visit.web_data
	WHERE p_yyyymmdd BETWEEN '2025-01-01' AND '2025-03-31'
	AND geo_country IN ('gbr', 'ind', 'usa')
),
t2 AS (
SELECT DISTINCT
	month, country,
	'shop app' AS platform,
	COUNT (DISTINCT mcvisid) AS loggedin_user_count
	FROM t1
	WHERE post_evar64 IS NOT NULL
	AND post_prop70 IN ('app:samsung sec ios', 'app:samsung sec', 'app')
	GROUP BY 1, 2
),
t3 AS (
SELECT DISTINCT
	month, country,
	'shop app' AS platform,
	COUNT (DISTINCT mcvisid) AS total_user_count
	PROM t1
	WHERE post_prop70 IN ('app:samsung sec ios', 'app:samsung sec', 'app')
	GROUP BY 1,2
)
SELECT
	t2.month, t2.country,
	"shop app" AS platform,
	ROUND ( (t2.loggedin_user_count + 100.0 / t3.total_user_count) , 2) AS percentage_guest_users
	FROM t2
	JOIN t3
	ON t2.month = t3.month AND t2.country = t3.country
	ORDER by 1,2
	