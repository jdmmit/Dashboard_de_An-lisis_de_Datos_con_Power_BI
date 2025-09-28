# Guía Completa: AdventureWorks2022.bak → Dashboard Power BI Profesional

## Resumen Ejecutivo

Esta guía proporciona un enfoque paso a paso para crear un dashboard profesional en Power BI utilizando la base de datos de ejemplo AdventureWorks2022. El proceso abarca desde la restauración de la base de datos hasta la publicación del dashboard final, incluyendo optimizaciones de rendimiento, mejores prácticas de modelado de datos y diseño UX. Se asume que el lector tiene conocimientos básicos de SQL Server, Power BI Desktop y acceso a un entorno de desarrollo con permisos administrativos.

El resultado final será un dashboard ejecutable con métricas clave de ventas, análisis geográfico y de productos, optimizado para rendimiento y listo para ser compartido con usuarios finales a través de Power BI Service.

## Sección A: Restauración de la Base de Datos (SSMS + T-SQL)

### Prerrequisitos
- SQL Server (2016 o superior) instalado y ejecutándose
- SSMS (SQL Server Management Studio) instalado
- Permisos de administrador en la instancia SQL Server
- Espacio suficiente en disco para los archivos de datos (~500MB)

### Paso 1: Preparar el archivo de backup
1. Copiar el archivo `AdventureWorks2022.bak` al directorio de backups de SQL Server (por defecto: `C:\Program Files\Microsoft SQL Server\MSSQL15.MSSQLSERVER\MSSQL\Backup`)
2. Verificar permisos de lectura en el archivo

### Paso 2: Identificar nombres lógicos de archivos
Ejecutar el siguiente script para obtener los nombres lógicos:

```sql
-- Obtener información del backup
RESTORE FILELISTONLY
FROM DISK = N'C:\Program Files\Microsoft SQL Server\MSSQL15.MSSQLSERVER\MSSQL\Backup\AdventureWorks2022.bak';
GO
```

**Resultado esperado:**
```
LogicalName              PhysicalName                    Type FileGroupName
AdventureWorks2022_Data  C:\...\AdventureWorks2022.mdf   D   PRIMARY
AdventureWorks2022_Log   C:\...\AdventureWorks2022_log.ldf L   NULL
```

### Paso 3: Restaurar la base de datos
```sql
-- Restaurar AdventureWorks2022 (ajustar rutas según tu configuración)
RESTORE DATABASE AdventureWorks2022
FROM DISK = N'C:\Program Files\Microsoft SQL Server\MSSQL15.MSSQLSERVER\MSSQL\Backup\AdventureWorks2022.bak'
WITH
  MOVE N'AdventureWorks2022_Data' TO N'C:\SQLData\AdventureWorks2022.mdf',
  MOVE N'AdventureWorks2022_Log'  TO N'C:\SQLLog\AdventureWorks2022_log.ldf',
  RECOVERY,
  REPLACE,
  STATS = 10; -- Muestra progreso cada 10%
GO
```

### Paso 4: Verificación de la restauración
```sql
-- Verificar que la base se restauró correctamente
USE AdventureWorks2022;
GO

-- Contar tablas principales
SELECT COUNT(*) AS TotalTables FROM sys.tables WHERE type = 'U';

-- Verificar tablas clave
SELECT TABLE_SCHEMA, TABLE_NAME
FROM INFORMATION_SCHEMA.TABLES
WHERE TABLE_TYPE = 'BASE TABLE'
  AND TABLE_SCHEMA IN ('Sales', 'Production', 'Person', 'HumanResources')
ORDER BY TABLE_SCHEMA, TABLE_NAME;
```

**Tablas clave encontradas:**
- Sales.SalesOrderDetail
- Sales.SalesOrderHeader
- Production.Product
- Person.Person
- HumanResources.Employee

## Sección B: Análisis del Esquema y Propuesta de Data Mart (Star Schema)

### Análisis del esquema original
La base AdventureWorks2022 tiene un esquema OLTP normalizado con las siguientes características:

**Tablas de hechos identificadas:**
- FactInternetSales (ventas en línea)
- FactInternetSalesReason (razones de venta)
- FactResellerSales (ventas a distribuidores)

**Tablas de dimensiones identificadas:**
- DimDate (fechas de venta)
- DimProduct (productos)
- DimProductSubcategory (subcategorías)
- DimProductCategory (categorías)
- DimCustomer (clientes)
- DimGeography (geografía)
- DimSalesTerritory (territorios de venta)
- DimEmployee (empleados)
- DimReseller (distribuidores)

### Beneficios del Star Schema
1. **Rendimiento mejorado:** Consultas más rápidas con menos JOINs
2. **Usabilidad en Power BI:** Navegación intuitiva y filtros eficientes
3. **Agregaciones optimizadas:** Mejor compresión en VertiPaq
4. **Mantenimiento simplificado:** Cambios en dimensiones no afectan hechos

### Propuesta de estructura del Data Mart

**Dimensional Model propuesto:**
- **Fact Table:** FactSales (combinación de Internet y Reseller sales)
- **Dimension Tables:** DimDate, DimProduct, DimCustomer, DimGeography, DimSalesTerritory

### Script T-SQL para crear el Data Mart

```sql
-- Crear base de datos para el Data Mart
CREATE DATABASE AdventureWorks_Mart;
GO

USE AdventureWorks_Mart;
GO

-- Crear tabla de dimensiones: DimDate
CREATE TABLE dbo.DimDate (
    DateKey INT PRIMARY KEY IDENTITY(20100101,1),
    DateValue DATE NOT NULL UNIQUE,
    Year INT NOT NULL,
    Quarter INT NOT NULL,
    Month INT NOT NULL,
    Day INT NOT NULL,
    MonthName VARCHAR(20) NOT NULL,
    QuarterName VARCHAR(20) NOT NULL,
    YearQuarter VARCHAR(20) NOT NULL,
    IsWeekend BIT NOT NULL DEFAULT 0,
    IsHoliday BIT NOT NULL DEFAULT 0,
    DaysInMonth INT NOT NULL,
    CONSTRAINT UK_DimDate_DateValue UNIQUE(DateValue)
);

-- Crear tabla de dimensiones: DimProduct
CREATE TABLE dbo.DimProduct (
    ProductKey INT PRIMARY KEY IDENTITY(1,1),
    ProductID INT NOT NULL,
    ProductName VARCHAR(100) NOT NULL,
    ProductNumber VARCHAR(50) NOT NULL,
    ProductCategory VARCHAR(50) NOT NULL,
    ProductSubcategory VARCHAR(50) NOT NULL,
    Color VARCHAR(30),
    Size VARCHAR(10),
    Weight DECIMAL(8,2),
    ListPrice DECIMAL(10,2) NOT NULL,
    StandardCost DECIMAL(10,2),
    SellStartDate DATE,
    SellEndDate DATE,
    DiscontinuedDate DATE,
    MakeFlag BIT NOT NULL,
    FinishedGoodsFlag BIT NOT NULL,
    SafetyStockLevel INT,
    ReorderPoint INT,
    DaysToManufacture INT,
    CONSTRAINT UK_DimProduct_ProductID UNIQUE(ProductID)
);

-- Crear tabla de dimensiones: DimCustomer
CREATE TABLE dbo.DimCustomer (
    CustomerKey INT PRIMARY KEY IDENTITY(1,1),
    CustomerID INT NOT NULL,
    CustomerName VARCHAR(200) NOT NULL,
    PersonType VARCHAR(2) NOT NULL,
    Title VARCHAR(8),
    FirstName VARCHAR(50),
    MiddleName VARCHAR(50),
    LastName VARCHAR(50),
    Suffix VARCHAR(10),
    EmailAddress VARCHAR(50),
    Phone VARCHAR(25),
    AccountNumber VARCHAR(20),
    CustomerType VARCHAR(20) NOT NULL,
    TerritoryID INT,
    TerritoryName VARCHAR(50),
    CountryRegionCode VARCHAR(3),
    [Group] VARCHAR(50),
    AnnualRevenue DECIMAL(19,4),
    AnnualSales DECIMAL(19,4),
    NumberOfEmployees INT,
    CONSTRAINT UK_DimCustomer_CustomerID UNIQUE(CustomerID)
);

-- Crear tabla de hechos: FactSales
CREATE TABLE dbo.FactSales (
    SalesKey BIGINT PRIMARY KEY IDENTITY(1,1),
    OrderDateKey INT NOT NULL,
    ShipDateKey INT,
    DueDateKey INT,
    CustomerKey INT NOT NULL,
    ProductKey INT NOT NULL,
    SalesOrderNumber VARCHAR(20) NOT NULL,
    SalesOrderDetailID INT NOT NULL,
    OrderQty INT NOT NULL,
    UnitPrice DECIMAL(10,2) NOT NULL,
    ExtendedAmount DECIMAL(10,2) NOT NULL,
    UnitPriceDiscount DECIMAL(10,2) NOT NULL DEFAULT 0,
    DiscountAmount DECIMAL(10,2) NOT NULL DEFAULT 0,
    ProductStandardCost DECIMAL(10,2) NOT NULL,
    TotalProductCost DECIMAL(10,2) NOT NULL,
    SalesAmount DECIMAL(10,2) NOT NULL,
    TaxAmount DECIMAL(10,2) NOT NULL DEFAULT 0,
    Freight DECIMAL(10,2) NOT NULL DEFAULT 0,
    CarrierTrackingNumber VARCHAR(25),
    PurchaseOrderNumber VARCHAR(25),
    OrderDate DATE NOT NULL,
    ShipDate DATE,
    DueDate DATE,
    OnlineOrderFlag BIT NOT NULL,
    SalesPersonID INT,
    TerritoryID INT,
    CreditCardID INT,
    CurrencyRateID INT,
    RevisionNumber TINYINT NOT NULL,
    ModifiedDate DATETIME NOT NULL DEFAULT GETDATE(),
    CONSTRAINT FK_FactSales_DimDate_Order FOREIGN KEY (OrderDateKey) REFERENCES DimDate(DateKey),
    CONSTRAINT FK_FactSales_DimDate_Ship FOREIGN KEY (ShipDateKey) REFERENCES DimDate(DateKey),
    CONSTRAINT FK_FactSales_DimDate_Due FOREIGN KEY (DueDateKey) REFERENCES DimDate(DateKey),
    CONSTRAINT FK_FactSales_DimCustomer FOREIGN KEY (CustomerKey) REFERENCES DimCustomer(CustomerKey),
    CONSTRAINT FK_FactSales_DimProduct FOREIGN KEY (ProductKey) REFERENCES DimProduct(ProductKey)
);

-- Crear índices para optimizar consultas
CREATE NONCLUSTERED INDEX IX_FactSales_OrderDate ON dbo.FactSales(OrderDateKey);
CREATE NONCLUSTERED INDEX IX_FactSales_Customer ON dbo.FactSales(CustomerKey);
CREATE NONCLUSTERED INDEX IX_FactSales_Product ON dbo.FactSales(ProductKey);
CREATE NONCLUSTERED INDEX IX_FactSales_Amount ON dbo.FactSales(SalesAmount);
```

## Sección C: Limpieza y Transformaciones SQL/Power Query

### Procedimiento ETL para poblar el Data Mart

```sql
-- ETL: Poblar DimDate (2010-2026)
WITH DateRange AS (
    SELECT DATEADD(day, number, '2010-01-01') AS DateValue
    FROM master..spt_values
    WHERE type = 'P' AND number BETWEEN 0 AND DATEDIFF(day, '2010-01-01', '2026-12-31')
)
INSERT INTO dbo.DimDate (
    DateValue, Year, Quarter, Month, Day, MonthName, QuarterName, YearQuarter, IsWeekend, DaysInMonth
)
SELECT
    DateValue,
    YEAR(DateValue) AS Year,
    DATEPART(quarter, DateValue) AS Quarter,
    MONTH(DateValue) AS Month,
    DAY(DateValue) AS Day,
    DATENAME(month, DateValue) AS MonthName,
    'Q' + CAST(DATEPART(quarter, DateValue) AS VARCHAR) AS QuarterName,
    CAST(YEAR(DateValue) AS VARCHAR) + '-Q' + CAST(DATEPART(quarter, DateValue) AS VARCHAR) AS YearQuarter,
    CASE WHEN DATEPART(weekday, DateValue) IN (1,7) THEN 1 ELSE 0 END AS IsWeekend,
    DAY(EOMONTH(DateValue)) AS DaysInMonth
FROM DateRange
WHERE DateValue <= '2026-12-31';
GO

-- ETL: Poblar DimProduct
INSERT INTO dbo.DimProduct (
    ProductID, ProductName, ProductNumber, ProductCategory, ProductSubcategory,
    Color, Size, Weight, ListPrice, StandardCost, SellStartDate, SellEndDate,
    DiscontinuedDate, MakeFlag, FinishedGoodsFlag, SafetyStockLevel, ReorderPoint, DaysToManufacture
)
SELECT
    p.ProductID,
    p.Name AS ProductName,
    p.ProductNumber,
    pc.Name AS ProductCategory,
    psc.Name AS ProductSubcategory,
    p.Color,
    p.Size,
    p.Weight,
    p.ListPrice,
    p.StandardCost,
    p.SellStartDate,
    p.SellEndDate,
    p.DiscontinuedDate,
    p.MakeFlag,
    p.FinishedGoodsFlag,
    p.SafetyStockLevel,
    p.ReorderPoint,
    p.DaysToManufacture
FROM AdventureWorks2022.Production.Product p
INNER JOIN AdventureWorks2022.Production.ProductSubcategory psc ON p.ProductSubcategoryID = psc.ProductSubcategoryID
INNER JOIN AdventureWorks2022.Production.ProductCategory pc ON psc.ProductCategoryID = pc.ProductCategoryID;
GO

-- ETL: Poblar DimCustomer
INSERT INTO dbo.DimCustomer (
    CustomerID, CustomerName, PersonType, Title, FirstName, MiddleName, LastName,
    Suffix, EmailAddress, Phone, AccountNumber, CustomerType, TerritoryID,
    TerritoryName, CountryRegionCode, [Group], AnnualRevenue, AnnualSales, NumberOfEmployees
)
SELECT
    c.CustomerID,
    COALESCE(p.LastName + ', ' + p.FirstName, s.Name) AS CustomerName,
    c.PersonType,
    p.Title,
    p.FirstName,
    p.MiddleName,
    p.LastName,
    p.Suffix,
    p.EmailAddress,
    p.Phone,
    c.AccountNumber,
    c.CustomerType,
    c.TerritoryID,
    st.Name AS TerritoryName,
    st.CountryRegionCode,
    st.[Group],
    c.AnnualRevenue,
    c.AnnualSales,
    c.NumberOfEmployees
FROM AdventureWorks2022.Sales.Customer c
LEFT JOIN AdventureWorks2022.Person.Person p ON c.PersonID = p.BusinessEntityID
LEFT JOIN AdventureWorks2022.Sales.Store s ON c.StoreID = s.BusinessEntityID
LEFT JOIN AdventureWorks2022.Sales.SalesTerritory st ON c.TerritoryID = st.TerritoryID;
GO

-- ETL: Poblar FactSales (combinar Internet y Reseller sales)
INSERT INTO dbo.FactSales (
    OrderDateKey, ShipDateKey, DueDateKey, CustomerKey, ProductKey,
    SalesOrderNumber, SalesOrderDetailID, OrderQty, UnitPrice, ExtendedAmount,
    UnitPriceDiscount, DiscountAmount, ProductStandardCost, TotalProductCost,
    SalesAmount, TaxAmount, Freight, CarrierTrackingNumber, PurchaseOrderNumber,
    OrderDate, ShipDate, DueDate, OnlineOrderFlag, SalesPersonID, TerritoryID,
    CreditCardID, CurrencyRateID, RevisionNumber, ModifiedDate
)
SELECT
    CONVERT(INT, CONVERT(VARCHAR, soh.OrderDate, 112)) AS OrderDateKey,
    CASE WHEN soh.ShipDate IS NOT NULL THEN CONVERT(INT, CONVERT(VARCHAR, soh.ShipDate, 112)) END AS ShipDateKey,
    CASE WHEN soh.DueDate IS NOT NULL THEN CONVERT(INT, CONVERT(VARCHAR, soh.DueDate, 112)) END AS DueDateKey,
    dc.CustomerKey,
    dp.ProductKey,
    soh.SalesOrderNumber,
    sod.SalesOrderDetailID,
    sod.OrderQty,
    sod.UnitPrice,
    sod.LineTotal AS ExtendedAmount,
    sod.UnitPriceDiscount,
    (sod.UnitPrice * sod.UnitPriceDiscount * sod.OrderQty) AS DiscountAmount,
    dp.StandardCost,
    (dp.StandardCost * sod.OrderQty) AS TotalProductCost,
    sod.LineTotal AS SalesAmount,
    ISNULL(soh.TaxAmt, 0) AS TaxAmount,
    ISNULL(soh.Freight, 0) AS Freight,
    soh.CarrierTrackingNumber,
    soh.PurchaseOrderNumber,
    soh.OrderDate,
    soh.ShipDate,
    soh.DueDate,
    soh.OnlineOrderFlag,
    soh.SalesPersonID,
    soh.TerritoryID,
    soh.CreditCardID,
    soh.CurrencyRateID,
    soh.RevisionNumber,
    soh.ModifiedDate
FROM AdventureWorks2022.Sales.SalesOrderHeader soh
INNER JOIN AdventureWorks2022.Sales.SalesOrderDetail sod ON soh.SalesOrderID = sod.SalesOrderID
INNER JOIN dbo.DimCustomer dc ON soh.CustomerID = dc.CustomerID
INNER JOIN dbo.DimProduct dp ON sod.ProductID = dp.ProductID
WHERE soh.OrderDate >= '2010-01-01' AND soh.OrderDate < '2027-01-01';
GO
```

## Sección D: Optimización en SQL Server

### Creación de índices para optimizar rendimiento

```sql
-- Índices en tabla de hechos para consultas típicas de Power BI
CREATE NONCLUSTERED INDEX IX_FactSales_Period_Customer_Product ON dbo.FactSales(OrderDateKey, CustomerKey, ProductKey)
INCLUDE (SalesAmount, TotalProductCost, OrderQty);

CREATE NONCLUSTERED INDEX IX_FactSales_Product_Period ON dbo.FactSales(ProductKey, OrderDateKey)
INCLUDE (SalesAmount, OrderQty, UnitPrice);

CREATE NONCLUSTERED INDEX IX_FactSales_Customer_Period ON dbo.FactSales(CustomerKey, OrderDateKey)
INCLUDE (SalesAmount, OnlineOrderFlag);

-- Índices en dimensiones
CREATE NONCLUSTERED INDEX IX_DimProduct_Category ON dbo.DimProduct(ProductCategory, ProductSubcategory);
CREATE NONCLUSTERED INDEX IX_DimCustomer_Territory ON dbo.DimCustomer(TerritoryID, CustomerType);
CREATE NONCLUSTERED INDEX IX_DimDate_Year_Month ON dbo.DimDate(Year, Month);

-- Actualizar estadísticas después de cargar datos
UPDATE STATISTICS dbo.FactSales WITH FULLSCAN;
UPDATE STATISTICS dbo.DimProduct WITH FULLSCAN;
UPDATE STATISTICS dbo.DimCustomer WITH FULLSCAN;
UPDATE STATISTICS dbo.DimDate WITH FULLSCAN;
GO
```

### Tablas agregadas para mejorar rendimiento

```sql
-- Tabla agregada por mes y categoría de producto
CREATE TABLE dbo.AggSalesByMonthCategory (
    Year INT NOT NULL,
    Month INT NOT NULL,
    ProductCategory VARCHAR(50) NOT NULL,
    TotalSales DECIMAL(15,2) NOT NULL,
    TotalCost DECIMAL(15,2) NOT NULL,
    TotalQuantity INT NOT NULL,
    OrderCount INT NOT NULL,
    CustomerCount INT NOT NULL,
    PRIMARY KEY (Year, Month, ProductCategory)
);

-- Poblar tabla agregada
INSERT INTO dbo.AggSalesByMonthCategory (Year, Month, ProductCategory, TotalSales, TotalCost, TotalQuantity, OrderCount, CustomerCount)
SELECT
    d.Year,
    d.Month,
    p.ProductCategory,
    SUM(f.SalesAmount) AS TotalSales,
    SUM(f.TotalProductCost) AS TotalCost,
    SUM(f.OrderQty) AS TotalQuantity,
    COUNT(DISTINCT f.SalesOrderNumber) AS OrderCount,
    COUNT(DISTINCT f.CustomerKey) AS CustomerCount
FROM dbo.FactSales f
INNER JOIN dbo.DimDate d ON f.OrderDateKey = d.DateKey
INNER JOIN dbo.DimProduct p ON f.ProductKey = p.ProductKey
GROUP BY d.Year, d.Month, p.ProductCategory;
GO
```

## Sección E: Decisión Import vs DirectQuery

### Recomendación: Import Mode
**Razón:** El dataset de AdventureWorks (~15M registros en hechos) cabe cómodamente en memoria. Los beneficios de Import superan las limitaciones:

**Ventajas de Import:**
- **Compresión VertiPaq:** Reducción de 80-90% en tamaño
- **Funciones DAX completas:** Time intelligence, cálculos complejos
- **Rendimiento superior:** Sub-segundo para consultas típicas
- **Offline capability:** Funciona sin conexión a SQL Server
- **Transformaciones optimizadas:** Power Query puede optimizar mejor

**Configuración recomendada:**
```sql
-- Configurar SQL Server para optimizar consultas de Power BI
EXEC sp_configure 'max degree of parallelism', 4;
EXEC sp_configure 'cost threshold for parallelism', 50;
RECONFIGURE;
```

## Sección F: Power Query - Pasos Exactos y Orden Recomendado

### 1. Conexión a SQL Server
```sql
-- Crear vista en SQL para simplificar conexión desde Power BI
CREATE VIEW vw_SalesDashboard AS
SELECT
    f.SalesKey,
    d.DateValue,
    d.Year,
    d.Month,
    d.Quarter,
    d.MonthName,
    c.CustomerName,
    c.TerritoryName,
    c.CountryRegionCode,
    p.ProductName,
    p.ProductCategory,
    p.ProductSubcategory,
    p.Color,
    f.OrderQty,
    f.UnitPrice,
    f.SalesAmount,
    f.TotalProductCost,
    f.OnlineOrderFlag,
    f.SalesOrderNumber
FROM dbo.FactSales f
INNER JOIN dbo.DimDate d ON f.OrderDateKey = d.DateKey
INNER JOIN dbo.DimCustomer c ON f.CustomerKey = c.CustomerKey
INNER JOIN dbo.DimProduct p ON f.ProductKey = p.ProductKey;
GO
```

### 2. Ejemplo de transformación M para FactSales
```m
let
    // Conexión a la fuente de datos
    Source = Sql.Database("TU_SERVIDOR", "AdventureWorks_Mart", [Query="SELECT * FROM vw_SalesDashboard WHERE DateValue >= '2010-01-01'"]),

    // Cambiar tipos de datos
    ChangedTypes = Table.TransformColumnTypes(Source,{
        {"DateValue", type date},
        {"Year", Int64.Type},
        {"Month", Int64.Type},
        {"Quarter", Int64.Type},
        {"OrderQty", Int64.Type},
        {"UnitPrice", type number},
        {"SalesAmount", type number},
        {"TotalProductCost", type number},
        {"OnlineOrderFlag", type logical}
    }),

    // Filtrar datos válidos
    FilteredRows = Table.SelectRows(ChangedTypes, each [SalesAmount] > 0),

    // Remover columnas innecesarias para el análisis
    RemovedColumns = Table.RemoveColumns(FilteredRows,{"SalesKey", "SalesOrderNumber"}),

    // Crear columna calculada para margen
    AddedMargin = Table.AddColumn(RemovedColumns, "Margin", each [SalesAmount] - [TotalProductCost], type number),

    // Crear columna calculada para margen %
    AddedMarginPct = Table.AddColumn(AddedMargin, "MarginPct", each if [SalesAmount] = 0 then 0 else [Margin] / [SalesAmount], type number),

    // Ordenar por fecha descendente
    SortedRows = Table.Sort(AddedMarginPct,{{"DateValue", Order.Descending}}),

    // Remover filas duplicadas si existen
    RemovedDuplicates = Table.Distinct(SortedRows)
in
    RemovedDuplicates
```

### 3. Ejemplo de transformación M para DimProduct
```m
let
    Source = Sql.Database("TU_SERVIDOR", "AdventureWorks_Mart"),
    dbo_DimProduct = Source{[Schema="dbo",Item="DimProduct"]}[Data],

    // Seleccionar columnas relevantes
    SelectedColumns = Table.SelectColumns(dbo_DimProduct,{
        "ProductKey", "ProductName", "ProductCategory",
        "ProductSubcategory", "Color", "ListPrice", "StandardCost"
    }),

    // Filtrar productos activos (sin fecha de discontinuación)
    FilteredActive = Table.SelectRows(SelectedColumns, each [DiscontinuedDate] = null),

    // Limpiar texto: Trim y capitalizar primera letra
    TrimmedText = Table.TransformColumns(FilteredActive,{
        {"ProductName", Text.Trim, type text},
        {"ProductCategory", Text.Trim, type text},
        {"ProductSubcategory", Text.Trim, type text}
    }),

    // Reemplazar valores nulos en Color por "Sin Color"
    ReplacedNulls = Table.ReplaceValue(TrimmedText, null, "Sin Color", Replacer.ReplaceValue, {"Color"}),

    // Filtrar precios válidos
    FilteredPrices = Table.SelectRows(ReplacedNulls, each [ListPrice] > 0),

    // Cambiar tipos
    ChangedTypes = Table.TransformColumnTypes(FilteredPrices,{
        {"ProductKey", Int64.Type},
        {"ListPrice", type number},
        {"StandardCost", type number}
    })
in
    ChangedTypes
```

## Sección G: Modelado en Power BI (Relaciones y Buenas Prácticas)

### Configuración de relaciones recomendadas

1. **Crear relaciones manualmente:**
   - FactSales → DimDate (OrderDateKey → DateKey)
   - FactSales → DimProduct (ProductKey → ProductKey)
   - FactSales → DimCustomer (CustomerKey → CustomerKey)

2. **Configuración de cardinalidad:**
   - Todas las relaciones: Many to One (*:1)
   - Cross filter direction: Single

3. **Configurar tabla de fechas:**
   - Marcar DimDate como "Mark as Date Table"
   - Seleccionar DateValue como columna de fecha

### Buenas prácticas de modelado

1. **Ocultar claves técnicas:**
   - Ocultar ProductKey, CustomerKey, DateKey en las vistas de reporte
   - Mostrar solo campos descriptivos

2. **Crear jerarquías:**
   - En DimDate: Year → Quarter → Month → Date
   - En DimProduct: Category → Subcategory → Product

3. **Configurar propiedades de columnas:**
   - Formato de fecha: dd/mm/yyyy
   - Formato de moneda: $ #,##0.00
   - Formato de porcentaje: 0.00%

## Sección H: Medidas DAX Esenciales

```dax
// =================================
// MEDIDAS DE VENTAS BÁSICAS
// =================================

Total Sales =
SUM('FactSales'[SalesAmount])

Total Cost =
SUM('FactSales'[TotalProductCost])

Total Quantity =
SUM('FactSales'[OrderQty])

Total Margin =
[Total Sales] - [Total Cost]

Margin % =
DIVIDE([Total Margin], [Total Sales], 0)

// =================================
// MEDIDAS DE TIEMPO
// =================================

Sales YTD =
CALCULATE(
    [Total Sales],
    DATESYTD('DimDate'[DateValue])
)

Sales LY =
CALCULATE(
    [Total Sales],
    SAMEPERIODLASTYEAR('DimDate'[DateValue])
)

Sales Growth % =
DIVIDE(
    [Total Sales] - [Sales LY],
    [Sales LY],
    0
)

// =================================
// MEDIDAS DE CLIENTES Y PRODUCTOS
// =================================

Average Order Value (AOV) =
DIVIDE(
    [Total Sales],
    DISTINCTCOUNT('FactSales'[SalesOrderNumber]),
    0
)

Total Customers =
DISTINCTCOUNT('FactSales'[CustomerKey])

New Customers =
CALCULATE(
    DISTINCTCOUNT('FactSales'[CustomerKey]),
    FILTER(
        'FactSales',
        'FactSales'[OrderDateKey] = MIN('DimDate'[DateKey])
    )
)

// =================================
// MEDIDAS AVANZADAS
// =================================

Top Product Sales =
MAXX(
    TOPN(1, VALUES('DimProduct'[ProductName]), [Total Sales]),
    [Total Sales]
)

Market Share % =
DIVIDE(
    [Total Sales],
    CALCULATE([Total Sales], ALL('DimProduct')),
    0
)

Cumulative Sales =
CALCULATE(
    [Total Sales],
    FILTER(
        ALL('DimDate'),
        'DimDate'[DateValue] <= MAX('DimDate'[DateValue])
    )
)
```

### Explicación de funciones DAX clave:
- **CALCULATE:** Modifica el contexto de filtro de una expresión
- **DATESYTD:** Filtra fechas desde inicio del año hasta la fecha actual
- **SAMEPERIODLASTYEAR:** Compara con el mismo período del año anterior
- **DIVIDE:** División segura que maneja división por cero
- **ALL:** Remueve filtros de una tabla o columna

## Sección I: Diseño del Dashboard (Página por Página)

### Página 1: Executive Overview
**Layout recomendado:**
```
┌─────────────────────────────────────┐
│              FILTROS GLOBALES       │ ← Slicers: Year, Territory, Product Category
├─────────────────┬───────────────────┤
│   KPI CARDS     │    TREND CHART    │
│  ┌───────────┐  │  ┌─────────────┐  │
│  │Total Sales│  │  │Line Chart   │  │
│  │  $XXX,XXX │  │  │Sales Trend  │  │
│  └───────────┘  │  │YTD vs LY    │  │
│  ┌───────────┐  │  └─────────────┘  │
│  │Margin %   │  │                   │
│  │   XX.X%   │  │   TOP 5 PRODUCTS │
│  └───────────┘  │  ┌─────────────┐  │
│                 │  │Bar Chart    │  │
│  ┌───────────┐  │  │Product Sales│  │
│  │Growth %   │  │  └─────────────┘  │
│  │  +XX.X%   │  │                   │
│  └───────────┘  │                   │
└─────────────────┴───────────────────┘
```

### Página 2: Sales Analysis
**Layout recomendado:**
```
┌─────────────────────────────────────┐
│              FILTROS                │ ← Date slicer, Customer Type
├─────────────────────────────────────┤
│           SALES BY CATEGORY         │
│  ┌─────────────────────────────────┐ │
│  │    Stacked Column Chart         │ │
│  │  Category → Sales Amount       │ │
│  └─────────────────────────────────┘ │
├─────────────────┬───────────────────┤
│   PRODUCT TABLE │   GEOGRAPHY MAP   │
│  ┌─────────────┐ │  ┌─────────────┐  │
│  │Top Products │ │  │Map Visual   │  │
│  │with Details │ │  │Sales by     │  │
│  └─────────────┘ │  │Region       │  │
│                 │  └─────────────┘  │
│   DRILLTHROUGH  │                   │
│   TO ORDER      │   METRICS CARDS   │
│   DETAILS       │  ┌─────────────┐  │
│                 │  │Avg Order    │  │
│                 │  │Value        │  │
│                 │  └─────────────┘  │
└─────────────────┴───────────────────┘
```

### Página 3: Customer Insights
**Layout recomendado:**
```
┌─────────────────────────────────────┐
│           CUSTOMER ANALYSIS         │
├─────────────────┬───────────────────┤
│  CUSTOMER MAP   │   CUSTOMER TABLE  │
│  ┌─────────────┐ │  ┌─────────────┐ │
│  │Sales by     │ │  │Customer     │ │
│  │Geography    │ │  │Segmentation│ │
│  └─────────────┘ │  └─────────────┘ │
├─────────────────┴───────────────────┤
│           COHORT ANALYSIS           │
│  ┌─────────────────────────────────┐ │
│  │    Area Chart - Customer        │ │
│  │    Retention over Time          │ │
│  └─────────────────────────────────┘ │
└─────────────────────────────────────┘
```

### Configuración UX recomendada:
1. **Paleta de colores:** 3 colores primarios + neutros
   - Primario: #0078D4 (azul corporativo)
   - Secundario: #16C79A (verde éxito)
   - Terciario: #F25022 (rojo alerta)
   - Fondo: #FFFFFF
   - Texto: #323130

2. **Configuración de filtros:**
   - Panel lateral derecho para filtros
   - Sincronización de slicers entre páginas
   - Filtros ocultos para seguridad RLS

## Sección J: Optimización en Power BI (Performance)

### Configuración de Incremental Refresh

1. **Configurar parámetros de fecha:**
```sql
-- Crear parámetros en Power Query
RangeStart = DateTime.Date(DateTime.LocalNow() - #duration(365, 0, 0, 0)),
RangeEnd = DateTime.Date(DateTime.LocalNow())
```

2. **Aplicar políticas de refresh:**
   - Tabla FactSales: Últimos 2 años
   - Tabla DimCustomer: Refresh completo
   - Tabla DimProduct: Refresh completo

3. **Configuración en Power BI:**
   - Archive data starting: 2 years before refresh date
   - Incrementally refresh data starting: 2 years before refresh date

### Optimizaciones adicionales:

```dax
// Medidas optimizadas para grandes datasets
Sales Last 12 Months =
CALCULATE(
    [Total Sales],
    DATESINPERIOD(
        'DimDate'[DateValue],
        LASTDATE('DimDate'[DateValue]),
        -365,
        DAY
    )
)

// Usar SUMMARIZECOLUMNS para mejor rendimiento
Top Customers =
TOPN(
    10,
    SUMMARIZECOLUMNS(
        'DimCustomer'[CustomerName],
        "TotalSales", [Total Sales]
    ),
    [TotalSales]
)
```

## Sección K: Publicación y Refresco

### Paso 1: Publicar en Power BI Service
1. File → Publish → Publish to Power BI
2. Seleccionar workspace de destino
3. Confirmar publicación

### Paso 2: Configurar Gateway (si es necesario)
```powershell
# Instalar gateway personal o enterprise
# Configurar conexión a SQL Server
# Probar conexión y permisos
```

### Paso 3: Configurar Schedule Refresh
1. En Power BI Service: Dataset → Settings → Scheduled refresh
2. Configurar frecuencia (diaria/semanal)
3. Configurar notificaciones de error

### Paso 4: Configurar Row Level Security (RLS)
```dax
-- Crear roles de seguridad
[SalesTerritory] = "North America"
[SalesTerritory] = "Europe"
[SalesTerritory] = "Pacific"
```

## Sección L: Testing, Validación y Checklist Final

### Consultas de reconciliación

```sql
-- Reconciliación 1: Total Sales vs Power BI
SELECT
    SUM(SalesAmount) as SQL_TotalSales,
    COUNT(*) as SQL_RecordCount
FROM AdventureWorks_Mart.dbo.FactSales
WHERE OrderDateKey BETWEEN 20100101 AND 20141231;

-- Reconciliación 2: Ventas por categoría
SELECT
    p.ProductCategory,
    SUM(f.SalesAmount) as CategorySales,
    COUNT(DISTINCT f.CustomerKey) as UniqueCustomers
FROM AdventureWorks_Mart.dbo.FactSales f
INNER JOIN AdventureWorks_Mart.dbo.DimProduct p ON f.ProductKey = p.ProductKey
WHERE f.OrderDateKey BETWEEN 20100101 AND 20141231
GROUP BY p.ProductCategory
ORDER BY CategorySales DESC;
```

### Checklist de validación

- [ ] Base de datos restaurada correctamente
- [ ] Data Mart poblado sin errores
- [ ] Índices creados y estadísticas actualizadas
- [ ] Conexión Power BI funcionando
- [ ] Todas las medidas DAX calculan correctamente
- [ ] Relaciones del modelo configuradas
- [ ] Filtros y slicers responden correctamente
- [ ] Performance de carga < 30 segundos
- [ ] Dashboard publicado exitosamente
- [ ] Gateway configurado (si aplica)
- [ ] Schedule refresh configurado
- [ ] RLS aplicado correctamente
- [ ] Usuarios pueden acceder al reporte

### Plan de despliegue

**Desarrollo:**
- Crear PBIX en ambiente local
- Validar datos y cálculos
- Optimizar rendimiento

**QA:**
- Probar en workspace de testing
- Validar con datos de prueba
- Revisión de UX y funcionalidad

**Producción:**
- Publicar a workspace de producción
- Configurar gateway si es necesario
- Programar refresh automático
- Compartir con usuarios finales

**Rollback:**
- Mantener versión anterior en backup
- Documentar pasos de reversión
- Probar procedimiento de rollback

## Glosario de Tablas y Campos Clave

**DimDate:**
- DateKey: Clave surrogate (INT)
- DateValue: Fecha real (DATE)
- Year, Month, Quarter: Jerarquías de tiempo

**DimProduct:**
- ProductKey: Clave surrogate (INT)
- ProductName: Nombre descriptivo
- ProductCategory, ProductSubcategory: Categorización
- ListPrice, StandardCost: Información financiera

**DimCustomer:**
- CustomerKey: Clave surrogate (INT)
- CustomerName: Nombre del cliente
- TerritoryName: Territorio geográfico
- CustomerType: Individual/Store

**FactSales:**
- SalesAmount: Monto de venta
- TotalProductCost: Costo total
- OrderQty: Cantidad pedida
- OrderDateKey: Referencia a fecha

---

**Notas finales:**
- Ajustar rutas de archivos según tu configuración de SQL Server
- Modificar nombres de servidor en las conexiones de Power BI
- Considerar volumen de datos para dimensionar recursos
- Documentar cualquier personalización realizada