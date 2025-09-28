#!/usr/bin/env python3
"""
Generador de datos sintéticos para simular AdventureWorks
Crea archivos CSV para DimDate, DimProduct, DimCustomer y FactSales
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# Configuración
OUTPUT_DIR = "data"
NUM_CUSTOMERS = 500
NUM_PRODUCTS = 50
NUM_ORDERS = 10000
START_DATE = datetime(2010, 1, 1)
END_DATE = datetime(2023, 12, 31)

# Crear directorio de salida
os.makedirs(OUTPUT_DIR, exist_ok=True)

def generate_dim_date():
    """Genera tabla de fechas"""
    print("Generando DimDate...")

    dates = []
    current_date = START_DATE

    while current_date <= END_DATE:
        date_key = int(current_date.strftime("%Y%m%d"))

        dates.append({
            'DateKey': date_key,
            'DateValue': current_date.date(),
            'Year': current_date.year,
            'Quarter': (current_date.month - 1) // 3 + 1,
            'Month': current_date.month,
            'Day': current_date.day,
            'MonthName': current_date.strftime("%B"),
            'QuarterName': f"Q{((current_date.month - 1) // 3 + 1)}",
            'YearQuarter': f"{current_date.year}-Q{((current_date.month - 1) // 3 + 1)}",
            'IsWeekend': 1 if current_date.weekday() >= 5 else 0,
            'IsHoliday': 0,  # Simplificado
            'DaysInMonth': current_date.replace(day=28, hour=12, minute=0, second=0, microsecond=0).day +
                          (current_date.month in [1, 3, 5, 7, 8, 10, 12]) * 2 +
                          (current_date.month == 2) * (0 if current_date.year % 4 else 2)
        })

        current_date += timedelta(days=1)

    df = pd.DataFrame(dates)
    df.to_csv(f"{OUTPUT_DIR}/DimDate.csv", index=False)
    print(f"DimDate generado: {len(df)} registros")
    return df

def generate_dim_product():
    """Genera tabla de productos"""
    print("Generando DimProduct...")

    categories = ["Bikes", "Components", "Clothing", "Accessories"]
    subcategories = {
        "Bikes": ["Mountain Bikes", "Road Bikes", "Touring Bikes"],
        "Components": ["Handlebars", "Bottom Brackets", "Brakes", "Chains", "Cranksets", "Derailleurs", "Forks", "Headsets", "Mountain Frames", "Pedals", "Road Frames", "Saddles", "Touring Frames", "Wheels"],
        "Clothing": ["Bib-Shorts", "Caps", "Gloves", "Jerseys", "Shorts", "Socks", "Tights", "Vests"],
        "Accessories": ["Bike Racks", "Bike Stands", "Bottles and Cages", "Cleaners", "Fenders", "Helmets", "Hydration Packs", "Lights", "Locks", "Panniers", "Pumps", "Tires and Tubes"]
    }

    colors = ["Red", "Blue", "Black", "White", "Silver", "Yellow", "Green", "Multi", None]
    sizes = ["XS", "S", "M", "L", "XL", None]

    products = []

    for i in range(1, NUM_PRODUCTS + 1):
        cat = random.choice(categories)
        subcat = random.choice(subcategories[cat])

        # Generar precio base por categoría
        base_price = {
            "Bikes": (500, 3000),
            "Components": (20, 200),
            "Clothing": (25, 150),
            "Accessories": (10, 100)
        }

        min_price, max_price = base_price[cat]
        list_price = round(random.uniform(min_price, max_price), 2)
        standard_cost = round(list_price * random.uniform(0.4, 0.8), 2)

        products.append({
            'ProductKey': i,
            'ProductID': i,
            'ProductName': f"{cat} {subcat} {i}",
            'ProductNumber': f"{cat[:3].upper()}-{i:04d}",
            'ProductCategory': cat,
            'ProductSubcategory': subcat,
            'Color': random.choice(colors),
            'Size': random.choice(sizes),
            'Weight': round(random.uniform(0.1, 50.0), 2) if cat in ["Bikes", "Components"] else None,
            'ListPrice': list_price,
            'StandardCost': standard_cost,
            'SellStartDate': START_DATE.date(),
            'SellEndDate': None,
            'DiscontinuedDate': None,
            'MakeFlag': True if cat == "Bikes" else False,
            'FinishedGoodsFlag': True,
            'SafetyStockLevel': random.randint(10, 100),
            'ReorderPoint': random.randint(5, 50),
            'DaysToManufacture': random.randint(0, 10)
        })

    df = pd.DataFrame(products)
    df.to_csv(f"{OUTPUT_DIR}/DimProduct.csv", index=False)
    print(f"DimProduct generado: {len(df)} registros")
    return df

def generate_dim_customer():
    """Genera tabla de clientes"""
    print("Generando DimCustomer...")

    first_names = ["John", "Jane", "Michael", "Sarah", "David", "Lisa", "James", "Maria", "Robert", "Jennifer", "William", "Michelle", "Richard", "Amanda", "Joseph", "Melissa", "Thomas", "Stephanie", "Christopher", "Rebecca"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Gonzalez", "Wilson", "Anderson", "Thomas", "Taylor", "Moore", "Jackson", "Martin"]

    territories = ["North America", "Europe", "Pacific", "South America", "Asia"]
    countries = ["United States", "Canada", "United Kingdom", "Germany", "France", "Australia", "Japan", "Brazil", "Mexico", "Spain"]

    customers = []

    for i in range(1, NUM_CUSTOMERS + 1):
        first = random.choice(first_names)
        last = random.choice(last_names)
        territory = random.choice(territories)
        country = random.choice(countries)

        customers.append({
            'CustomerKey': i,
            'CustomerID': i,
            'CustomerName': f"{first} {last}",
            'PersonType': 'IN',  # Individual
            'Title': random.choice([None, 'Mr.', 'Ms.', 'Mrs.', 'Dr.']),
            'FirstName': first,
            'MiddleName': random.choice([None, 'A.', 'B.', 'C.']),
            'LastName': last,
            'Suffix': random.choice([None, 'Jr.', 'Sr.', 'III']),
            'EmailAddress': f"{first.lower()}.{last.lower()}@example.com",
            'Phone': f"({random.randint(100,999)}) {random.randint(100,999)}-{random.randint(1000,9999)}",
            'AccountNumber': f"ACC-{i:010d}",
            'CustomerType': 'Individual',
            'TerritoryID': hash(territory) % 10 + 1,
            'TerritoryName': territory,
            'CountryRegionCode': country[:3].upper(),
            'Group': random.choice(['North America', 'Europe', 'Asia Pacific']),
            'AnnualRevenue': round(random.uniform(50000, 500000), 2),
            'AnnualSales': round(random.uniform(1000, 10000), 2),
            'NumberOfEmployees': random.randint(1, 100)
        })

    df = pd.DataFrame(customers)
    df.to_csv(f"{OUTPUT_DIR}/DimCustomer.csv", index=False)
    print(f"DimCustomer generado: {len(df)} registros")
    return df

def generate_fact_sales(dim_date, dim_product, dim_customer):
    """Genera tabla de hechos de ventas"""
    print("Generando FactSales...")

    sales = []
    date_keys = dim_date['DateKey'].tolist()
    product_keys = dim_product['ProductKey'].tolist()
    customer_keys = dim_customer['CustomerKey'].tolist()

    # Crear algunas ventas recurrentes para clientes
    regular_customers = random.sample(customer_keys, int(len(customer_keys) * 0.3))

    for order_num in range(1, NUM_ORDERS + 1):
        # Fechas aleatorias
        order_date_key = random.choice(date_keys)
        order_date_obj = pd.to_datetime(str(order_date_key), format='%Y%m%d')

        # Generar fechas válidas
        ship_offset = random.randint(1, 14)
        due_offset = random.randint(1, 7)

        ship_date_obj = order_date_obj + pd.Timedelta(days=ship_offset)
        due_date_obj = order_date_obj + pd.Timedelta(days=due_offset)

        # Convertir de vuelta a formato YYYYMMDD
        ship_date_key = int(ship_date_obj.strftime('%Y%m%d'))
        due_date_key = int(due_date_obj.strftime('%Y%m%d'))

        # Cliente
        customer_key = random.choice(customer_keys)
        is_online = random.choice([True, False])

        # Productos en la orden (1-5 productos)
        num_products = random.randint(1, 5)
        order_products = random.sample(product_keys, num_products)

        for prod_idx, product_key in enumerate(order_products):
            product = dim_product[dim_product['ProductKey'] == product_key].iloc[0]
            quantity = random.randint(1, 10)

            unit_price = product['ListPrice']
            discount = random.uniform(0, 0.3) if random.random() < 0.4 else 0
            unit_price_discount = unit_price * discount
            extended_amount = (unit_price - unit_price_discount) * quantity
            total_cost = product['StandardCost'] * quantity

            sales.append({
                'SalesKey': len(sales) + 1,
                'OrderDateKey': order_date_key,
                'ShipDateKey': ship_date_key,
                'DueDateKey': due_date_key,
                'CustomerKey': customer_key,
                'ProductKey': product_key,
                'SalesOrderNumber': f"SO{order_num:06d}",
                'SalesOrderDetailID': (order_num - 1) * 5 + prod_idx + 1,
                'OrderQty': quantity,
                'UnitPrice': unit_price,
                'ExtendedAmount': extended_amount,
                'UnitPriceDiscount': unit_price_discount,
                'DiscountAmount': unit_price_discount * quantity,
                'ProductStandardCost': product['StandardCost'],
                'TotalProductCost': total_cost,
                'SalesAmount': extended_amount,
                'TaxAmount': extended_amount * 0.08,  # 8% tax
                'Freight': random.uniform(5, 50),
                'CarrierTrackingNumber': f"TRK{random.randint(100000,999999)}",
                'PurchaseOrderNumber': random.choice([None, f"PO{order_num:06d}"]),
                'OrderDate': pd.to_datetime(str(order_date_key), format='%Y%m%d').date(),
                'ShipDate': pd.to_datetime(ship_date_key, format='%Y%m%d').date(),
                'DueDate': pd.to_datetime(due_date_key, format='%Y%m%d').date(),
                'OnlineOrderFlag': 1 if is_online else 0,
                'SalesPersonID': random.randint(250, 290) if not is_online else None,
                'TerritoryID': hash(dim_customer[dim_customer['CustomerKey'] == customer_key]['TerritoryName'].iloc[0]) % 10 + 1,
                'CreditCardID': random.randint(1, 20000) if is_online else None,
                'CurrencyRateID': 1,
                'RevisionNumber': 1,
                'ModifiedDate': datetime.now()
            })

    df = pd.DataFrame(sales)
    df.to_csv(f"{OUTPUT_DIR}/FactSales.csv", index=False)
    print(f"FactSales generado: {len(df)} registros")
    return df

def main():
    """Función principal"""
    print("🚀 Iniciando generación de datos AdventureWorks...")
    print("=" * 60)

    # Generar dimensiones
    dim_date = generate_dim_date()
    dim_product = generate_dim_product()
    dim_customer = generate_dim_customer()

    print()

    # Generar hechos
    fact_sales = generate_fact_sales(dim_date, dim_product, dim_customer)

    print()
    print("✅ Generación completada!")
    print("=" * 60)
    print("📊 Resumen:")
    print(f"  - DimDate: {len(dim_date)} registros")
    print(f"  - DimProduct: {len(dim_product)} registros")
    print(f"  - DimCustomer: {len(dim_customer)} registros")
    print(f"  - FactSales: {len(fact_sales)} registros")
    print()
    print(f"📁 Archivos CSV generados en: {os.path.abspath(OUTPUT_DIR)}")
    print()

    # Mostrar estadísticas básicas
    total_sales = fact_sales['SalesAmount'].sum()
    total_orders = fact_sales['SalesOrderNumber'].nunique()
    avg_order_value = total_sales / total_orders

    print("💰 Estadísticas clave:")
    print(f"  - Ventas totales: ${total_sales:,.2f}")
    print(f"  - Órdenes totales: {total_orders:,}")
    print(f"  - Valor promedio por orden: ${avg_order_value:.2f}")
    print(f"  - Período: {START_DATE.date()} a {END_DATE.date()}")

if __name__ == "__main__":
    main()