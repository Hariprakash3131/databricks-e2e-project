# Commands used

## Milestone 0
- winget install Git, Python 3.12, VS Code, ODBC Driver 18, Azure CLI, Databricks CLI
- code --install-extension ms-mssql.mssql
- python -m venv .venv
- pip install -r requirements.txt

## Milestone 1
- python 00_synthetic_data\run_generate.py   # writes the 5 CSVs to 00_synthetic_data\data


## Milestone 1B
- Resource group rg-dbxproject (UAE North)
- Event Hubs namespace (Standard, 1 TU), event hub `orders` (1 partition, 24 h retention)
- Policies: producer-send-policy (Send), databricks-read-policy (Listen)
- python 00_synthetic_data\eventhub_producer.py --dry-run --max-orders 3
- python 00_synthetic_data\eventhub_producer.py --max-orders 10

## Milestone 1C
- Azure SQL: server sqlserver-ops-xx, database restaurantops (General Purpose serverless, 1 vCore, auto-pause 1 h)
- Networking: public endpoint, client IP added, Azure services allowed
- python 00_synthetic_data\run_sql.py <file.sql>   # runs each .sql file below
- sql/01_create_tables.sql
- python 00_synthetic_data\load_csvs.py
- sql/00_lakeflow_utility_script.sql (official Databricks utility script, v1.7)
- sql/02_enable_ct_cdc.sql (CT 14 DAYS + CDC on 5 tables)
- sql/03_checks.sql (--part A after load, --part B after CT/CDC)
