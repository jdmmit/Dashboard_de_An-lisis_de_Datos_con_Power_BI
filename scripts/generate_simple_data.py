#!/usr/bin/env python3
"""
Generador simple y rápido de datos para AdventureWorks
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import os

# Configuración
OUTPUT_DIR = "data"
NUM_CUSTOMERS = 100
NUM_PRODUCTS = 20
NUM_ORDERS = 2000

def generate_simple_data():
    """Genera datos simples para demostración"""
    print("🚀 Generando datos simples para AdventureWorks...")

    # Crear directorio
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 1. Generar DimDate
    print("Generando DimDate...")
    start_date = datetime(2020, 1, 1)
    dates = []
    for i in range(365 * 4):  # 4 años
        current = start_date + timedelta(days=i)
        dates.append({
            'DateKey': int(current.strftime("%Y%m%d")),
            'DateValue': current.date(),
            'Year': current.year,
            'Month': current.month,
            'Quarter': (current.month - 1) // 3 + 1
        })

    df_dates = pd.DataFrame(dates)
    df_dates.to_csv(f"{OUTPUT_DIR}/DimDate.csv", index=False)
    print(f"✓ {len(df_dates)} fechas generadas")

    # 2. Generar DimProduct
    print("Generando DimProduct...")
    products = []
    categories = ["Bikes", "Components", "Clothing", "Accessories"]

    for i in range(1, NUM_PRODUCTS + 1):
        cat = random.choice(categories)
        products.append({
            'ProductKey': i,
            'ProductName': f"Product {i}",
            'ProductCategory': cat,
            'ListPrice': round(random.uniform(10, 1000), 2),
            'StandardCost': round(random.uniform(5, 800), 2)
        })

    df_products = pd.DataFrame(products)
    df_products.to_csv(f"{OUTPUT_DIR}/DimProduct.csv", index=False)
    print(f"✓ {len(df_products)} productos generados")

    # 3. Generar DimCustomer
    print("Generando DimCustomer...")
    customers = []
    territories = ["North America", "Europe", "Pacific"]

    for i in range(1, NUM_CUSTOMERS + 1):
        customers.append({
            'CustomerKey': i,
            'CustomerName': f"Customer {i}",
            'TerritoryName': random.choice(territories)
        })

    df_customers = pd.DataFrame(customers)
    df_customers.to_csv(f"{OUTPUT_DIR}/DimCustomer.csv", index=False)
    print(f"✓ {len(df_customers)} clientes generados")

    # 4. Generar FactSales
    print("Generando FactSales...")
    sales = []

    for order_id in range(1, NUM_ORDERS + 1):
        # Fechas aleatorias
        random_date = random.choice(dates)
        order_date_key = random_date['DateKey']

        # Cliente aleatorio
        customer_key = random.randint(1, NUM_CUSTOMERS)

        # 1-3 productos por orden
        num_products = random.randint(1, 3)
        order_products = random.sample(range(1, NUM_PRODUCTS + 1), num_products)

        for product_key in order_products:
            product = df_products[df_products['ProductKey'] == product_key].iloc[0]
            quantity = random.randint(1, 5)

            sales_amount = product['ListPrice'] * quantity
            total_cost = product['StandardCost'] * quantity

            sales.append({
                'SalesKey': len(sales) + 1,
                'OrderDateKey': order_date_key,
                'CustomerKey': customer_key,
                'ProductKey': product_key,
                'OrderQty': quantity,
                'UnitPrice': product['ListPrice'],
                'SalesAmount': sales_amount,
                'TotalProductCost': total_cost
            })

    df_sales = pd.DataFrame(sales)
    df_sales.to_csv(f"{OUTPUT_DIR}/FactSales.csv", index=False)
    print(f"✓ {len(df_sales)} ventas generadas")

    # Mostrar estadísticas
    total_sales = df_sales['SalesAmount'].sum()
    total_orders = df_sales['SalesKey'].nunique()
    print("
💰 Estadísticas:"    print(f"  - Ventas totales: ${total_sales:,.",.2f")
    print(f"  - Órdenes: {total_orders:,",")
    print(f"  - Ticket promedio: ${total_sales/total_orders:."2f")

    print(f"\n✅ ¡Datos generados exitosamente en {OUTPUT_DIR}!")

if __name__ == "__main__":
    generate_simple_data()