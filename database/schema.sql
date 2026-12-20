PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS settings (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS clients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT DEFAULT '',
    email TEXT DEFAULT '',
    business_name TEXT DEFAULT '',
    service_type TEXT DEFAULT '',
    monthly_fee REAL DEFAULT 0.0,
    start_date TEXT NOT NULL,
    next_renewal_date TEXT NOT NULL,
    subscription_status TEXT DEFAULT 'نشط',
    payment_status TEXT DEFAULT 'غير مدفوع',
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS client_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    payment_date TEXT NOT NULL,
    payment_method TEXT DEFAULT 'نقدي',
    period_covered TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS websites (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER,
    site_name TEXT NOT NULL,
    site_url TEXT DEFAULT '',
    domain_registrar TEXT DEFAULT '',
    domain_expiry_date TEXT,
    hosting_provider TEXT DEFAULT '',
    hosting_expiry_date TEXT,
    ssl_expiry_date TEXT,
    renewal_cost REAL DEFAULT 0.0,
    alert_days_before INTEGER DEFAULT 30,
    status TEXT DEFAULT 'نشط',
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS website_renewals (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    website_id INTEGER NOT NULL,
    item_type TEXT NOT NULL, -- domain / hosting / ssl
    old_expiry_date TEXT,
    new_expiry_date TEXT NOT NULL,
    cost REAL DEFAULT 0.0,
    renewal_date TEXT NOT NULL,
    notes TEXT DEFAULT '',
    FOREIGN KEY (website_id) REFERENCES websites(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS seo_projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER,
    site_name TEXT NOT NULL,
    site_url TEXT DEFAULT '',
    seo_service_type TEXT DEFAULT '',
    monthly_fee REAL DEFAULT 0.0,
    start_date TEXT NOT NULL,
    next_renewal_date TEXT NOT NULL,
    target_keywords TEXT DEFAULT '',
    status TEXT DEFAULT 'نشط',
    progress_notes TEXT DEFAULT '',
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS seo_payments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    seo_project_id INTEGER NOT NULL,
    amount REAL NOT NULL,
    payment_date TEXT NOT NULL,
    payment_method TEXT DEFAULT 'نقدي',
    notes TEXT DEFAULT '',
    FOREIGN KEY (seo_project_id) REFERENCES seo_projects(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS google_ads_accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    client_id INTEGER,
    business_name TEXT NOT NULL,
    ads_account_id TEXT DEFAULT '',
    campaign_type TEXT DEFAULT 'بحث',
    monthly_budget REAL DEFAULT 0.0,
    management_fee REAL DEFAULT 0.0,
    start_date TEXT NOT NULL,
    next_renewal_date TEXT NOT NULL,
    account_status TEXT DEFAULT 'نشط',
    payment_status TEXT DEFAULT 'غير مدفوع',
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS google_ads_monthly_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ads_account_id INTEGER NOT NULL,
    month_label TEXT NOT NULL, -- YYYY-MM
    budget_spent REAL DEFAULT 0.0,
    management_fee REAL DEFAULT 0.0,
    payment_status TEXT DEFAULT 'غير مدفوع',
    performance_notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(ads_account_id, month_label),
    FOREIGN KEY (ads_account_id) REFERENCES google_ads_accounts(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT DEFAULT '',
    client_id INTEGER,
    project_type TEXT DEFAULT '',
    project_id INTEGER,
    start_date TEXT NOT NULL,
    due_date TEXT NOT NULL,
    priority TEXT DEFAULT 'متوسطة',
    status TEXT DEFAULT 'جديدة', -- جديدة / قيد التنفيذ / مكتملة / مؤجلة
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS financial_transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tx_type TEXT NOT NULL, -- income / expense
    category TEXT DEFAULT '',
    client_id INTEGER,
    project_ref TEXT DEFAULT '',
    tx_date TEXT NOT NULL,
    amount REAL NOT NULL,
    payment_method TEXT DEFAULT 'نقدي',
    description TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS invoices (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_number TEXT UNIQUE NOT NULL,
    client_id INTEGER,
    client_name_snapshot TEXT NOT NULL,
    issue_date TEXT NOT NULL,
    total_amount REAL NOT NULL,
    payment_status TEXT DEFAULT 'غير مدفوعة',
    notes TEXT DEFAULT '',
    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (client_id) REFERENCES clients(id) ON DELETE SET NULL
);

CREATE TABLE IF NOT EXISTS invoice_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    invoice_id INTEGER NOT NULL,
    description TEXT NOT NULL,
    amount REAL NOT NULL,
    FOREIGN KEY (invoice_id) REFERENCES invoices(id) ON DELETE CASCADE
);
