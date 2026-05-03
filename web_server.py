import sqlite3
from flask import Flask, render_template_string
from collections import OrderedDict

app = Flask(__name__)

DB_NAME = "lakshiya_enterprices.db"

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Godown Live Inventory - Lakshiya Baliyan Enterprises</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
    <style>
        * { box-sizing: border-box; margin: 0; padding: 0; }
        body { 
            font-family: 'Inter', 'Segoe UI', sans-serif; 
            background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%); 
            min-height: 100vh;
            padding: 16px; 
            color: #e2e8f0;
        }
        .header {
            text-align: center;
            padding: 24px 16px;
            background: linear-gradient(135deg, #1e3a5f 0%, #0f2440 100%);
            border-radius: 16px;
            margin-bottom: 20px;
            box-shadow: 0 8px 32px rgba(0,0,0,0.3);
            border: 1px solid rgba(255,255,255,0.08);
        }
        .header h1 {
            font-size: 22px;
            font-weight: 700;
            color: #f8fafc;
            letter-spacing: -0.5px;
        }
        .header .subtitle {
            font-size: 13px;
            color: #94a3b8;
            margin-top: 4px;
        }
        .header .live-badge {
            display: inline-block;
            background: #22c55e;
            color: white;
            font-size: 11px;
            font-weight: 600;
            padding: 3px 10px;
            border-radius: 20px;
            margin-top: 8px;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.7; }
        }
        .summary-bar {
            display: flex;
            gap: 10px;
            margin-bottom: 20px;
            flex-wrap: wrap;
        }
        .summary-card {
            flex: 1;
            min-width: 100px;
            background: rgba(30,41,59,0.8);
            border-radius: 12px;
            padding: 14px;
            text-align: center;
            border: 1px solid rgba(255,255,255,0.06);
        }
        .summary-card .num {
            font-size: 22px;
            font-weight: 700;
            color: #f8fafc;
        }
        .summary-card .label {
            font-size: 11px;
            color: #94a3b8;
            margin-top: 2px;
        }

        /* Volume Group */
        .volume-group {
            margin-bottom: 16px;
            border-radius: 12px;
            overflow: hidden;
            box-shadow: 0 4px 16px rgba(0,0,0,0.2);
            border: 1px solid rgba(255,255,255,0.06);
        }
        .group-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            padding: 12px 16px;
            font-weight: 700;
            font-size: 14px;
            color: #1e293b;
            cursor: pointer;
        }
        .group-header .group-total {
            font-size: 13px;
            font-weight: 600;
            background: rgba(0,0,0,0.15);
            padding: 3px 10px;
            border-radius: 8px;
        }
        
        /* Color bands for different volume groups */
        .vol-125ML { background: linear-gradient(90deg, #f59e0b, #fbbf24); }
        .vol-180ML { background: linear-gradient(90deg, #f97316, #fb923c); }
        .vol-250ML { background: linear-gradient(90deg, #ef4444, #f87171); color: white; }
        .vol-300ML { background: linear-gradient(90deg, #8b5cf6, #a78bfa); color: white; }
        .vol-330ML { background: linear-gradient(90deg, #6366f1, #818cf8); color: white; }
        .vol-400ML { background: linear-gradient(90deg, #14b8a6, #2dd4bf); }
        .vol-500ML { background: linear-gradient(90deg, #0ea5e9, #38bdf8); }
        .vol-600ML { background: linear-gradient(90deg, #22c55e, #4ade80); }
        .vol-750ML { background: linear-gradient(90deg, #ec4899, #f472b6); color: white; }
        .vol-1LTR { background: linear-gradient(90deg, #3b82f6, #60a5fa); color: white; }
        .vol-2LTR { background: linear-gradient(90deg, #10b981, #34d399); }
        .vol-default { background: linear-gradient(90deg, #64748b, #94a3b8); }

        table {
            width: 100%;
            border-collapse: collapse;
            background: #1e293b;
        }
        th {
            padding: 10px 12px;
            text-align: left;
            font-size: 11px;
            font-weight: 600;
            color: #94a3b8;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            background: #0f172a;
            border-bottom: 1px solid rgba(255,255,255,0.06);
        }
        td {
            padding: 10px 12px;
            font-size: 13px;
            border-bottom: 1px solid rgba(255,255,255,0.04);
            color: #cbd5e1;
        }
        tr:hover td {
            background: rgba(255,255,255,0.03);
        }
        .pid-cell {
            color: #64748b;
            font-size: 12px;
            font-weight: 500;
        }
        .name-cell {
            font-weight: 600;
            color: #f1f5f9;
        }
        .mrp-cell {
            font-weight: 600;
            color: #fbbf24;
        }
        .stock-cell {
            font-weight: 700;
            font-size: 14px;
        }
        .stock-ok { color: #22c55e; }
        .stock-low { color: #f87171; }
        .stock-zero { color: #ef4444; opacity: 0.5; }
        .stock-badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 10px;
            font-weight: 600;
        }
        .badge-ok { background: rgba(34,197,94,0.15); color: #4ade80; }
        .badge-low { background: rgba(239,68,68,0.15); color: #f87171; }
        .badge-out { background: rgba(239,68,68,0.2); color: #ef4444; }

        /* Subtotal Row */
        .subtotal-row td {
            background: rgba(255,255,255,0.05);
            font-weight: 700;
            color: #f8fafc;
            border-top: 2px solid rgba(255,255,255,0.1);
            font-size: 14px;
        }

        .footer {
            text-align: center;
            padding: 20px;
            font-size: 11px;
            color: #475569;
        }
        
        /* Auto-refresh indicator */
        .refresh-info {
            text-align: center;
            font-size: 11px;
            color: #475569;
            margin-bottom: 12px;
        }
    </style>
</head>
<body>
    <div class="header">
        <h1>📦 Godown Live Stock</h1>
        <div class="subtitle">Lakshiya Baliyan Enterprises</div>
        <div class="live-badge">🔴 LIVE</div>
    </div>

    <div class="summary-bar">
        <div class="summary-card">
            <div class="num">{{ total_items }}</div>
            <div class="label">Total Products</div>
        </div>
        <div class="summary-card">
            <div class="num">{{ total_stock }}</div>
            <div class="label">Total Stock</div>
        </div>
        <div class="summary-card">
            <div class="num">{{ low_stock_count }}</div>
            <div class="label">⚠️ Low Stock</div>
        </div>
        <div class="summary-card">
            <div class="num">{{ volume_count }}</div>
            <div class="label">Categories & Sizes</div>
        </div>
    </div>

    <div class="refresh-info">Auto-refreshes every 30 seconds • Last: {{ timestamp }}</div>

    {% for group_name, group in grouped_items.items() %}
    <div class="volume-group">
        <div class="group-header vol-{{ group.volume|replace('.','') if group.volume else 'default' }}">
            <span>📦 {{ group_name }}</span>
            <span class="group-total">{{ group.products|length }} items • Stock: {{ group.total_stock }}</span>
        </div>
        <table>
            <thead>
                <tr>
                    <th>PID</th>
                    <th>Product Name</th>
                    <th>Category</th>
                    <th>MRP ₹</th>
                    <th>Opening</th>
                    <th>Inward</th>
                    <th>Current</th>
                    <th>Status</th>
                </tr>
            </thead>
            <tbody>
                {% for item in group.products %}
                <tr>
                    <td class="pid-cell">{{ item.PID }}</td>
                    <td class="name-cell">{{ item.Name }}</td>
                    <td>{{ item.Category }}</td>
                    <td class="mrp-cell">₹{{ "%.0f"|format(item.MRP) }}</td>
                    <td>{{ item.OpeningStock }}</td>
                    <td>{{ item.InwardStock }}</td>
                    <td class="stock-cell {% if item.CurrentStock == 0 %}stock-zero{% elif item.CurrentStock < 10 %}stock-low{% else %}stock-ok{% endif %}">
                        {{ item.CurrentStock }}
                    </td>
                    <td>
                        {% if item.CurrentStock == 0 %}
                        <span class="stock-badge badge-out">OUT</span>
                        {% elif item.CurrentStock < 10 %}
                        <span class="stock-badge badge-low">LOW</span>
                        {% else %}
                        <span class="stock-badge badge-ok">OK</span>
                        {% endif %}
                    </td>
                </tr>
                {% endfor %}
                <tr class="subtotal-row">
                    <td colspan="4">{{ group_name }} Total</td>
                    <td>{{ group.total_opening }}</td>
                    <td>{{ group.total_inward }}</td>
                    <td>{{ group.total_stock }}</td>
                    <td></td>
                </tr>
            </tbody>
        </table>
    </div>
    {% endfor %}

    <div class="footer">
        © Lakshiya Baliyan Enterprises • Powered by Beverages Stock Tracker
    </div>

    <script>
        // Auto-refresh every 30 seconds
        setTimeout(function(){ location.reload(); }, 30000);
    </script>
</body>
</html>
"""

def get_inventory_grouped():
    """Fetch inventory and group by Category and Volume (PackSize), sorted."""
    try:
        conn = sqlite3.connect(DB_NAME, timeout=5)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Inventory WHERE Name != 'TOTAL' ORDER BY Category, Volume, Name")
        items = [dict(r) for r in cursor.fetchall()]
        conn.close()
        
        # Define a sort key that extracts numeric value from volume strings
        def vol_sort_key(v):
            if not v:
                return 99999
            v = str(v).upper().strip()
            num = ''.join(c for c in v if c.isdigit() or c == '.')
            try:
                val = float(num)
            except ValueError:
                return 99999
            if 'LTR' in v or 'L' in v.split('M')[0][-1:] == 'L':
                val *= 1000  # Convert liters to ML for sorting
            return val
        
        # Extract unique (Category, Volume) pairs
        cat_vol_pairs = sorted(list(set((i.get('Category', 'Other'), i.get('Volume', 'Other')) for i in items)), 
                               key=lambda x: (x[0], vol_sort_key(x[1])))
        
        grouped = OrderedDict()
        for cat, vol in cat_vol_pairs:
            vol_items = [i for i in items if i.get('Category', 'Other') == cat and i.get('Volume', 'Other') == vol]
            if vol_items:
                group_name = f"{cat} - {vol}"
                grouped[group_name] = {
                    'products': vol_items,
                    'total_stock': sum(i.get('CurrentStock', 0) for i in vol_items),
                    'total_opening': sum(i.get('OpeningStock', 0) for i in vol_items),
                    'total_inward': sum(i.get('InwardStock', 0) for i in vol_items),
                    'category': cat,
                    'volume': vol
                }
        
        return grouped, items
    except Exception as e:
        print(f"Web DB Read Error: {e}")
        return OrderedDict(), []

@app.route('/')
def index():
    from datetime import datetime
    grouped, all_items = get_inventory_grouped()
    
    total_items = len(all_items)
    total_stock = sum(i.get('CurrentStock', 0) for i in all_items)
    low_stock_count = sum(1 for i in all_items if i.get('CurrentStock', 0) < 10)
    volume_count = len(grouped)
    timestamp = datetime.now().strftime('%H:%M:%S')
    
    return render_template_string(
        HTML_TEMPLATE,
        grouped_items=grouped,
        total_items=total_items,
        total_stock=total_stock,
        low_stock_count=low_stock_count,
        volume_count=volume_count,
        timestamp=timestamp
    )

def run_server():
    app.run(host='0.0.0.0', port=5000, debug=False)

if __name__ == '__main__':
    run_server()
