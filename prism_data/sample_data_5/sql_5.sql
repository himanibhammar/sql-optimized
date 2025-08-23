/*
Title- Customer Service Summary in last 1 month
Purpose - SIEL team is planning to understand the service data summary for month of december.
Data Analysis Conditions
Region/Country - India
1. How many service request was raised in a month in india.
2. How many in MX and How many in CE..
3. Type of Service request and count.
4. Bifurcation of MX device in service request.
5. Total spend on servicing/repair cost by India service team.
*/
-- bigdata-platform-data.csd 2gz'. repair history primary key service transaction id

--1. How many service request was raised an a month in India 
select count(distinct service_transaction_id)
FROM 'bigdata-sa-data.csd_2gz'.'repair_history'
where country_code = 'IND'
and service_transaction_type = 'Service Request'
and repair_register_date BETWEEN DATE('2024-12-01') AND DATE('2024-12-31')

--2. How many in MX and How many in CE
select product_category_sub, count(distinct service_transaction_id)
FROM bigdata-sa-data.csd_2gz.repair_history
where country_code = 'IND'
--and service_transaction_type= 'Service Request'
and repair_register_date BETWEEN DATE('2024-12-01') AND DATE('2024-12-31')
group by 1
order by 2 desc

--3. Type of Service request and count. 
select service_transaction_type, count(distinct service_transaction_id)
FROM 'bigdata-sa-data.csd_2gz'.'repair_history'
where country code = 'IND'
--and service transaction type = "Service Request: --'Service Order'
and repair_register_date BETWEEN DATE('2024-12-01') AND DATE('2024-12-31' )
group by 1
order by 2 desc

--4. Bifurcation of MX device in service request.
select symptom_category, symptom_category_sub, count(distinct service_transaction_id)
FROM bigdata-sa-data.csd_2gz.repair_history 
where country_code = 'IND'
--and service_transaction_type = 'Service Request' --'Service Order'
and repair_register_date BETWEEN DATE('2024-12-01') AND DATE('2024-12-31')
and product_category = 'Mobile'
group by l 
order by 2 desc

--5. Bifurcation of CE device in service request, 
select symptom_category, count(distinct service_transaction_id)
FROM
bigdata-platform-data.csd_2gz.repair_history
where country_code = 'IND'
--and service transaction type "service Request' "Service Order'
and repair_register_date BETWEEN DATE('2024-12-01') AND DATE('2024-12-31')
and product_category = 'Home Appliances'
Group by 1
Order by 2 desc