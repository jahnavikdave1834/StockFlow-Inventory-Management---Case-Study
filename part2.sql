CREATE TABLE companies (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE warehouses (
    id              SERIAL PRIMARY KEY,
    company_id      INT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    name            VARCHAR(255) NOT NULL,
    address         TEXT,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE suppliers (
    id              SERIAL PRIMARY KEY,
    name            VARCHAR(255) NOT NULL,
    contact_email   VARCHAR(255),
    contact_phone   VARCHAR(50),
    website         VARCHAR(255),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE company_suppliers (
    company_id      INT REFERENCES companies(id) ON DELETE CASCADE,
    supplier_id     INT REFERENCES suppliers(id) ON DELETE CASCADE,
    account_number  VARCHAR(100),
    PRIMARY KEY (company_id, supplier_id)
);

CREATE TABLE products (
    id              SERIAL PRIMARY KEY,
    company_id      INT NOT NULL REFERENCES companies(id) ON DELETE CASCADE,
    supplier_id     INT REFERENCES suppliers(id) ON DELETE SET NULL,
    name            VARCHAR(255) NOT NULL,
    sku             VARCHAR(100) NOT NULL UNIQUE,
    description     TEXT,
    price           NUMERIC(12, 4) NOT NULL CHECK (price >= 0),
    product_type    VARCHAR(50) DEFAULT 'standard',
    low_stock_threshold INT NOT NULL DEFAULT 10,
    is_active       BOOLEAN DEFAULT TRUE,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE inventory (
    id              SERIAL PRIMARY KEY,
    product_id      INT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    warehouse_id    INT NOT NULL REFERENCES warehouses(id) ON DELETE CASCADE,
    quantity        INT NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (product_id, warehouse_id)
);

CREATE TABLE inventory_transactions (
    id              SERIAL PRIMARY KEY,
    product_id      INT NOT NULL REFERENCES products(id),
    warehouse_id    INT NOT NULL REFERENCES warehouses(id),
    change_qty      INT NOT NULL,
    reason          VARCHAR(50) NOT NULL,
    reference_id    INT,
    performed_by    INT REFERENCES users(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE bundle_items (
    bundle_id       INT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    component_id    INT NOT NULL REFERENCES products(id) ON DELETE RESTRICT,
    quantity        INT NOT NULL CHECK (quantity > 0),
    PRIMARY KEY (bundle_id, component_id),
    CHECK (bundle_id <> component_id)
);

CREATE TABLE sales_orders (
    id              SERIAL PRIMARY KEY,
    company_id      INT NOT NULL REFERENCES companies(id),
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE sales_order_items (
    id              SERIAL PRIMARY KEY,
    order_id        INT NOT NULL REFERENCES sales_orders(id) ON DELETE CASCADE,
    product_id      INT NOT NULL REFERENCES products(id),
    warehouse_id    INT NOT NULL REFERENCES warehouses(id),
    quantity        INT NOT NULL CHECK (quantity > 0),
    unit_price      NUMERIC(12, 4) NOT NULL
);

CREATE INDEX idx_products_company     ON products(company_id);
CREATE INDEX idx_products_sku         ON products(sku);
CREATE INDEX idx_inventory_product    ON inventory(product_id);
CREATE INDEX idx_inventory_warehouse  ON inventory(warehouse_id);
CREATE INDEX idx_inv_tx_product_date  ON inventory_transactions(product_id, created_at DESC);
CREATE INDEX idx_sales_items_product  ON sales_order_items(product_id, warehouse_id);