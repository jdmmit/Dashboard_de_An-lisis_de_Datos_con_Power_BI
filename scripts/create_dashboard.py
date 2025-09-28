#!/usr/bin/env python3
"""
Dashboard HTML simple para AdventureWorks
Crea visualizaciones usando los datos CSV generados
"""

import pandas as pd
import json
import os

def load_data():
    """Cargar datos"""
    print("📊 Cargando datos...")

    sales_data = pd.read_csv("data/FactSales.csv")
    dim_product = pd.read_csv("data/DimProduct.csv")
    dim_date = pd.read_csv("data/DimDate.csv")

    # Merge data
    data = sales_data.merge(dim_product, on='ProductKey', how='left')
    data = data.merge(dim_date, left_on='OrderDateKey', right_on='DateKey', how='left')

    print(f"✅ Datos cargados: {len(data)} registros")
    return data

def create_kpis(data):
    """Crear KPIs"""
    total_sales = data['SalesAmount'].sum()
    total_orders = data['SalesOrderNumber'].nunique()
    total_customers = data['CustomerKey'].nunique()
    avg_order = total_sales / total_orders

    return {
        'total_sales': f"${total_sales:,.2f}",
        'total_orders': f"{total_orders:,}",
        'total_customers': f"{total_customers:,}",
        'avg_order': f"${avg_order:.2f}"
    }

def create_dashboard():
    """Crear dashboard HTML"""
    print("🎨 Generando dashboard...")

    # Cargar datos
    data = load_data()
    kpis = create_kpis(data)

    # Crear datos para gráficos
    category_sales = data.groupby('ProductCategory')['SalesAmount'].sum().reset_index()
    monthly_sales = data.groupby(['Year', 'Month'])['SalesAmount'].sum().reset_index()
    monthly_sales['period'] = monthly_sales['Year'].astype(str) + '-' + monthly_sales['Month'].astype(str).str.zfill(2)

    top_products = data.groupby('ProductName')['SalesAmount'].sum().nlargest(10).reset_index()

    # Crear HTML
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Dashboard AdventureWorks</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #f0f2f5; }}
            .header {{ background: #0078d4; color: white; padding: 20px; text-align: center; border-radius: 8px; margin-bottom: 20px; }}
            .kpi-container {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: 20px; margin-bottom: 30px; }}
            .kpi-card {{ background: white; padding: 20px; border-radius: 8px; text-align: center; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            .kpi-value {{ font-size: 2em; font-weight: bold; color: #0078d4; }}
            .kpi-label {{ color: #666; font-size: 0.9em; text-transform: uppercase; }}
            .charts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }}
            .chart {{ background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
            @media (max-width: 768px) {{ .charts {{ grid-template-columns: 1fr; }} }}
        </style>
    </head>
    <body>
        <div class="header">
            <h1>Dashboard de Ventas AdventureWorks</h1>
            <p>Análisis profesional con datos sintéticos</p>
        </div>

        <div class="kpi-container">
            <div class="kpi-card">
                <div class="kpi-value">{kpis['total_sales']}</div>
                <div class="kpi-label">Ventas Totales</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value">{kpis['total_orders']}</div>
                <div class="kpi-label">Órdenes Totales</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value">{kpis['total_customers']}</div>
                <div class="kpi-label">Clientes</div>
            </div>
            <div class="kpi-card">
                <div class="kpi-value">{kpis['avg_order']}</div>
                <div class="kpi-label">Ticket Promedio</div>
            </div>
        </div>

        <div class="charts">
            <div class="chart">
                <h3>Ventas por Categoría</h3>
                <div id="category-chart" style="height: 400px;"></div>
            </div>
            <div class="chart">
                <h3>Tendencia Mensual</h3>
                <div id="monthly-chart" style="height: 400px;"></div>
            </div>
        </div>

        <script>
            // Datos para gráficos
            const categoryData = {category_sales.to_json(orient='records')};
            const monthlyData = {monthly_sales.to_json(orient='records')};
            const topProductsData = {top_products.to_json(orient='records')};

            // Gráfico de categorías
            const categoryTrace = {{
                x: {category_sales['ProductCategory'].tolist()},
                y: {category_sales['SalesAmount'].tolist()},
                type: 'bar',
                marker: {{color: '#0078d4'}}
            }};

            Plotly.newPlot('category-chart', [categoryTrace], {{
                title: 'Ventas por Categoría de Producto',
                xaxis: {{title: 'Categoría'}},
                yaxis: {{title: 'Ventas ($)'}}
            }});

            // Gráfico mensual
            const monthlyTrace = {{
                x: {monthly_sales['period'].tolist()},
                y: {monthly_sales['SalesAmount'].tolist()},
                type: 'scatter',
                mode: 'lines+markers',
                line: {{color: '#16c79a'}}
            }};

            Plotly.newPlot('monthly-chart', [monthlyTrace], {{
                title: 'Tendencia de Ventas Mensual',
                xaxis: {{title: 'Período'}},
                yaxis: {{title: 'Ventas ($)'}}
            }});
        </script>
    </body>
    </html>
    """

    # Guardar archivo
    with open("dashboard_adventureworks.html", "w", encoding="utf-8") as f:
        f.write(html)

    print("✅ Dashboard creado exitosamente!")
    print("📁 Archivo: dashboard_adventureworks.html")
    print("🌐 Ábrelo en tu navegador para ver el dashboard interactivo")

if __name__ == "__main__":
    if not os.path.exists("data/FactSales.csv"):
        print("❌ Error: No se encontraron los archivos CSV")
        print("   Ejecuta primero: python generate_adventureworks_fast.py")
    else:
        create_dashboard()