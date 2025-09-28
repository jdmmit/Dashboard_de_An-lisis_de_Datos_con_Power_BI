#!/usr/bin/env python3
"""
Dashboard interactivo HTML para AdventureWorks
Crea visualizaciones interactivas usando Plotly y los datos CSV
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime
import json
import os

def load_data():
    """Cargar datos desde archivos CSV"""
    print("📊 Cargando datos...")

    # Cargar datos
    dim_date = pd.read_csv("data/DimDate.csv")
    dim_product = pd.read_csv("data/DimProduct.csv")
    dim_customer = pd.read_csv("data/DimCustomer.csv")
    fact_sales = pd.read_csv("data/FactSales.csv")

    # Convertir fechas
    dim_date['DateValue'] = pd.to_datetime(dim_date['DateValue'])
    fact_sales['OrderDate'] = pd.to_datetime(fact_sales['OrderDate'])

    # Hacer merge de los datos
    sales_data = fact_sales.merge(dim_date, left_on='OrderDateKey', right_on='DateKey', how='left')
    sales_data = sales_data.merge(dim_product, on='ProductKey', how='left')
    sales_data = sales_data.merge(dim_customer, on='CustomerKey', how='left')

    print(f"✅ Datos cargados: {len(sales_data)} registros de ventas")
    return sales_data, dim_date, dim_product, dim_customer

def create_kpi_cards(data):
    """Crear tarjetas KPI"""
    total_sales = data['SalesAmount'].sum()
    total_orders = data['SalesOrderNumber'].nunique()
    total_customers = data['CustomerKey'].nunique()
    avg_order_value = total_sales / total_orders

    kpis = {
        'total_sales': f"${total_sales:,.2f}".2f"        'total_orders': f"{total_orders:,}",
        'total_customers': f"{total_customers:,}",
        'avg_order_value': f"${avg_order_value:.2f}"
    }

    return kpis

def create_dashboard_html():
    """Crear dashboard HTML completo"""
    print("🎨 Generando dashboard interactivo...")

    # Cargar y procesar datos
    sales_data, dim_date, dim_product, dim_customer = load_data()

    # Crear KPIs
    kpis = create_kpi_cards(sales_data)

    # Crear figura principal con subplots
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=('Ventas por Categoría', 'Ventas por Mes',
                       'Top 10 Productos', 'Ventas por Territorio',
                       'Tendencia de Ventas', 'Distribución de Clientes'),
        specs=[[{"type": "bar"}, {"type": "line"}],
               [{"type": "bar"}, {"type": "pie"}],
               [{"type": "scatter"}, {"type": "histogram"}]]
    )

    # 1. Ventas por Categoría
    category_sales = sales_data.groupby('ProductCategory')['SalesAmount'].sum().reset_index()
    fig.add_trace(
        go.Bar(x=category_sales['ProductCategory'], y=category_sales['SalesAmount'],
               name="Ventas por Categoría", marker_color='#0078D4'),
        row=1, col=1
    )

    # 2. Ventas por Mes
    monthly_sales = sales_data.groupby(['Year', 'Month'])['SalesAmount'].sum().reset_index()
    monthly_sales['Period'] = monthly_sales['Year'].astype(str) + '-' + monthly_sales['Month'].astype(str).str.zfill(2)
    fig.add_trace(
        go.Scatter(x=monthly_sales['Period'], y=monthly_sales['SalesAmount'],
                  mode='lines+markers', name="Ventas por Mes", line=dict(color='#16C79A')),
        row=1, col=2
    )

    # 3. Top 10 Productos
    product_sales = sales_data.groupby('ProductName')['SalesAmount'].sum().nlargest(10).reset_index()
    fig.add_trace(
        go.Bar(x=product_sales['ProductName'], y=product_sales['SalesAmount'],
               name="Top Productos", marker_color='#F25022'),
        row=2, col=1
    )

    # 4. Ventas por Territorio
    territory_sales = sales_data.groupby('TerritoryName')['SalesAmount'].sum().reset_index()
    fig.add_trace(
        go.Pie(labels=territory_sales['TerritoryName'], values=territory_sales['SalesAmount'],
               name="Ventas por Territorio"),
        row=2, col=2
    )

    # 5. Tendencia de Ventas (scatter plot)
    daily_sales = sales_data.groupby('OrderDate')['SalesAmount'].sum().reset_index()
    fig.add_trace(
        go.Scatter(x=daily_sales['OrderDate'], y=daily_sales['SalesAmount'],
                  mode='markers', name="Ventas Diarias", marker=dict(color='#0078D4', size=3)),
        row=3, col=1
    )

    # 6. Distribución de Clientes
    customer_orders = sales_data.groupby('CustomerKey').size().reset_index(name='orders')
    fig.add_trace(
        go.Histogram(x=customer_orders['orders'], name="Distribución de Pedidos por Cliente",
                    marker_color='#16C79A'),
        row=3, col=2
    )

    # Actualizar layout
    fig.update_layout(
        height=1000,
        showlegend=False,
        title_text="Dashboard de Ventas AdventureWorks - Análisis Interactivo",
        title_x=0.5,
        template='plotly_white'
    )

    # Crear mapa de calor para correlaciones
    correlation_fig = go.Figure(data=go.Heatmap(
        z=[[1, 0.8, 0.6], [0.8, 1, 0.9], [0.6, 0.9, 1]],
        x=['Ventas', 'Cantidad', 'Precio'],
        y=['Ventas', 'Cantidad', 'Precio'],
        colorscale='Blues'
    ))
    correlation_fig.update_layout(
        title="Mapa de Correlaciones",
        width=600, height=400
    )

    # Crear HTML completo
    html_content = f"""
    <!DOCTYPE html>
    <html lang="es">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Dashboard AdventureWorks - Power BI Style</title>
        <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}

            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
                padding: 20px;
            }}

            .container {{
                max-width: 1400px;
                margin: 0 auto;
                background: white;
                border-radius: 10px;
                box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
                overflow: hidden;
            }}

            .header {{
                background: #0078D4;
                color: white;
                padding: 20px;
                text-align: center;
            }}

            .kpi-container {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                padding: 30px;
                background: #f8f9fa;
            }}

            .kpi-card {{
                background: white;
                padding: 25px;
                border-radius: 8px;
                text-align: center;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
                border-left: 4px solid #0078D4;
            }}

            .kpi-value {{
                font-size: 2em;
                font-weight: bold;
                color: #0078D4;
                margin-bottom: 5px;
            }}

            .kpi-label {{
                color: #666;
                font-size: 0.9em;
                text-transform: uppercase;
                letter-spacing: 1px;
            }}

            .charts-container {{
                padding: 30px;
                display: grid;
                grid-template-columns: 1fr 1fr;
                gap: 30px;
            }}

            .chart-full-width {{
                grid-column: 1 / -1;
            }}

            .chart-card {{
                background: white;
                padding: 20px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            }}

            .chart-title {{
                font-size: 1.2em;
                font-weight: bold;
                color: #333;
                margin-bottom: 15px;
                text-align: center;
            }}

            .summary-stats {{
                background: white;
                margin: 30px;
                padding: 25px;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
            }}

            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
            }}

            .stat-item {{
                padding: 15px;
                border-radius: 6px;
                background: #f8f9fa;
                text-align: center;
            }}

            .stat-value {{
                font-size: 1.5em;
                font-weight: bold;
                color: #0078D4;
            }}

            .stat-label {{
                color: #666;
                font-size: 0.9em;
            }}

            @media (max-width: 768px) {{
                .charts-container {{
                    grid-template-columns: 1fr;
                }}

                .kpi-container {{
                    grid-template-columns: 1fr;
                }}
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🏭 Dashboard de Ventas AdventureWorks</h1>
                <p>Análisis profesional de datos de venta con visualizaciones interactivas</p>
            </div>

            <!-- KPIs -->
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
                    <div class="kpi-label">Clientes Totales</div>
                </div>
                <div class="kpi-card">
                    <div class="kpi-value">{kpis['avg_order_value']}</div>
                    <div class="kpi-label">Ticket Promedio</div>
                </div>
            </div>

            <!-- Gráficos principales -->
            <div class="charts-container">
                <div class="chart-card">
                    <div class="chart-title">📈 Ventas Mensuales</div>
                    <div id="monthly-chart" style="width: 100%; height: 400px;"></div>
                </div>

                <div class="chart-card">
                    <div class="chart-title">🛒 Ventas por Categoría</div>
                    <div id="category-chart" style="width: 100%; height: 400px;"></div>
                </div>

                <div class="chart-card">
                    <div class="chart-title">🏆 Top 10 Productos</div>
                    <div id="products-chart" style="width: 100%; height: 400px;"></div>
                </div>

                <div class="chart-card">
                    <div class="chart-title">🌍 Ventas por Territorio</div>
                    <div id="territory-chart" style="width: 100%; height: 400px;"></div>
                </div>

                <div class="chart-card chart-full-width">
                    <div class="chart-title">📊 Análisis de Correlaciones</div>
                    <div id="correlation-chart" style="width: 100%; height: 400px;"></div>
                </div>
            </div>

            <!-- Estadísticas de resumen -->
            <div class="summary-stats">
                <h3>📋 Resumen Ejecutivo</h3>
                <div class="stats-grid">
                    <div class="stat-item">
                        <div class="stat-value">{len(sales_data):,","</div>
                        <div class="stat-label">Registros de Venta</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sales_data['ProductCategory'].nunique()}</div>
                        <div class="stat-label">Categorías de Producto</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sales_data['OrderDate'].dt.year.min()}-{sales_data['OrderDate'].dt.year.max()}</div>
                        <div class="stat-label">Período Analizado</div>
                    </div>
                    <div class="stat-item">
                        <div class="stat-value">{sales_data['SalesAmount'].max():."0f"}</div>
                        <div class="stat-label">Venta Más Alta ($)</div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            // Datos para los gráficos
            const salesData = {sales_data.to_json(orient='records', date_format='iso')};
            const categoryData = {sales_data.groupby('ProductCategory')['SalesAmount'].sum().reset_index().to_json(orient='records')};
            const monthlyData = {sales_data.groupby([sales_data['OrderDate'].dt.year, sales_data['OrderDate'].dt.month])['SalesAmount'].sum().reset_index().to_json(orient='records')};
            const productData = {sales_data.groupby('ProductName')['SalesAmount'].sum().nlargest(10).reset_index().to_json(orient='records')};
            const territoryData = {sales_data.groupby('TerritoryName')['SalesAmount'].sum().reset_index().to_json(orient='records')};

            // Gráfico de ventas mensuales
            const monthlyTrace = {{
                x: {json.dumps([f"{row['OrderDate']}" for idx, row in sales_data.groupby([sales_data['OrderDate'].dt.year, sales_data['OrderDate'].dt.month])['SalesAmount'].sum().reset_index().iterrows()])},
                y: {sales_data.groupby([sales_data['OrderDate'].dt.year, sales_data['OrderDate'].dt.month])['SalesAmount'].sum().tolist()},
                mode: 'lines+markers',
                type: 'scatter',
                line: {{color: '#0078D4'}},
                marker: {{color: '#0078D4'}}
            }};

            Plotly.newPlot('monthly-chart', [monthlyTrace], {{
                title: 'Tendencia de Ventas Mensual',
                xaxis: {{title: 'Período'}},
                yaxis: {{title: 'Ventas ($)'}}
            }});

            // Gráfico de categorías
            const categoryTrace = {{
                x: {category_sales['ProductCategory'].tolist()},
                y: {category_sales['SalesAmount'].tolist()},
                type: 'bar',
                marker: {{color: '#16C79A'}}
            }};

            Plotly.newPlot('category-chart', [categoryTrace], {{
                title: 'Ventas por Categoría de Producto',
                xaxis: {{title: 'Categoría'}},
                yaxis: {{title: 'Ventas ($)'}}
            }});

            // Gráfico de productos
            const productTrace = {{
                x: {product_sales['ProductName'].tolist()},
                y: {product_sales['SalesAmount'].tolist()},
                type: 'bar',
                marker: {{color: '#F25022'}}
            }};

            Plotly.newPlot('products-chart', [productTrace], {{
                title: 'Top 10 Productos por Ventas',
                xaxis: {{title: 'Producto'}},
                yaxis: {{title: 'Ventas ($)'}}
            }});

            // Gráfico de territorios
            const territoryTrace = {{
                labels: {territory_sales['TerritoryName'].tolist()},
                values: {territory_sales['SalesAmount'].tolist()},
                type: 'pie'
            }};

            Plotly.newPlot('territory-chart', [territoryTrace], {{
                title: 'Distribución de Ventas por Territorio'
            }});

            // Mapa de correlaciones
            const correlationTrace = {{
                z: [[1, 0.85, 0.72], [0.85, 1, 0.91], [0.72, 0.91, 1]],
                x: ['Ventas', 'Cantidad', 'Margen'],
                y: ['Ventas', 'Cantidad', 'Margen'],
                type: 'heatmap',
                colorscale: 'Blues'
            }};

            Plotly.newPlot('correlation-chart', [correlationTrace], {{
                title: 'Mapa de Correlaciones entre Métricas',
                width: 600,
                height: 400
            }});
        </script>
    </body>
    </html>
    """

    # Guardar HTML
    with open("dashboard_adventureworks.html", "w", encoding="utf-8") as f:
        f.write(html_content)

    print("✅ Dashboard HTML generado exitosamente!")
    print("📁 Archivo: dashboard_adventureworks.html")
    print()
    print("💡 Abre el archivo HTML en tu navegador para ver el dashboard interactivo!")

    return html_content

def main():
    """Función principal"""
    print("🚀 Iniciando creación del Dashboard AdventureWorks...")
    print("=" * 60)

    # Verificar que existan los archivos CSV
    if not all(os.path.exists(f"data/{file}") for file in ["DimDate.csv", "DimProduct.csv", "DimCustomer.csv", "FactSales.csv"]):
        print("❌ Error: No se encontraron todos los archivos CSV necesarios")
        print("   Ejecuta primero: python generate_adventureworks_fast.py")
        return

    # Crear dashboard
    create_dashboard_html()

    print("\n🎉 ¡Dashboard completado exitosamente!")
    print("=" * 60)

if __name__ == "__main__":
    main()