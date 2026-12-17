
import { useEffect, useState } from "react";
import { Bar } from "react-chartjs-2";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend,
} from "chart.js";

import {
  Wallet,
  Plus,
  Trash2,
  TrendingUp,
  Receipt,
  Search,
  RefreshCw,
} from "lucide-react";

ChartJS.register(
  CategoryScale,
  LinearScale,
  BarElement,
  Tooltip,
  Legend
);

const API = import.meta.env.VITE_API_URL || "";

const CATEGORIES = [
  "Food",
  "Transport",
  "Shopping",
  "Bills",
  "Entertainment",
  "Healthcare",
  "Other",
];

const today = new Date().toISOString().slice(0, 10);
const currentMonth = today.slice(0, 7);

async function api(path, options = {}) {
  const response = await fetch(`${API}/api${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  const data = await response.json();

  if (!response.ok) {
    throw new Error(data.error || "Something went wrong.");
  }

  return data;
}

export default function App() {
  const [expenses, setExpenses] = useState([]);
  const [summary, setSummary] = useState({
    total_spending: 0,
    transaction_count: 0,
    average_transaction: 0,
    category_breakdown: {},
  });

  const [form, setForm] = useState({
    description: "",
    amount: "",
    category: "Food",
    expense_date: today,
  });

  const [editingId, setEditingId] = useState(null);
  const [search, setSearch] = useState("");
  const [selectedCategory, setSelectedCategory] = useState("All");
  const [month, setMonth] = useState(currentMonth);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function loadData() {
    setLoading(true);
    setError("");

    try {
      const [expenseData, summaryData] = await Promise.all([
        api(
          `/expenses?category=${encodeURIComponent(selectedCategory)}&month=${month}&q=${encodeURIComponent(search)}`
        ),
        api(
          `/summary?year=${month.slice(0, 4)}&month=${month.slice(5, 7)}`
        ),
      ]);

      setExpenses(expenseData);
      setSummary(summaryData);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    loadData();
  }, [selectedCategory, month, search]);

  async function submitExpense(event) {
    event.preventDefault();
    setError("");

    try {
      const url = editingId
        ? `/expenses/${editingId}`
        : "/expenses";

      await api(url, {
        method: editingId ? "PUT" : "POST",
        body: JSON.stringify(form),
      });

      resetForm();
      await loadData();
    } catch (err) {
      setError(err.message);
    }
  }

  function resetForm() {
    setForm({
      description: "",
      amount: "",
      category: "Food",
      expense_date: today,
    });

    setEditingId(null);
  }

  function editExpense(expense) {
    setEditingId(expense.id);

    setForm({
      description: expense.description,
      amount: String(expense.amount),
      category: expense.category,
      expense_date: expense.expense_date,
    });

    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  async function deleteExpense(id) {
    if (!window.confirm("Delete this expense?")) return;

    try {
      await api(`/expenses/${id}`, { method: "DELETE" });
      await loadData();
    } catch (err) {
      setError(err.message);
    }
  }

  const chartData = {
    labels: Object.keys(summary.category_breakdown),
    datasets: [
      {
        label: "Spending",
        data: Object.values(summary.category_breakdown),
        backgroundColor: [
          "#6366f1",
          "#0ea5e9",
          "#f59e0b",
          "#10b981",
          "#ec4899",
          "#8b5cf6",
          "#64748b",
        ],
        borderRadius: 8,
      },
    ],
  };

  const money = (value) =>
    new Intl.NumberFormat("en-PK", {
      style: "currency",
      currency: "PKR",
      maximumFractionDigits: 2,
    }).format(value || 0);

  return (
    <main className="app-container">
      <header className="topbar">
        <div className="brand">
          <div className="brand-icon">
            <Wallet size={24} />
          </div>
          <div>
            <h2>ExpenseFlow</h2>
            <span>Smart Expense Tracker</span>
          </div>
        </div>

        <button className="refresh-btn" onClick={loadData}>
          <RefreshCw size={17} /> Refresh
        </button>
      </header>

      <section className="welcome">
        <div>
          <p className="eyebrow">PERSONAL FINANCE DASHBOARD</p>
          <h1>Manage your money smarter.</h1>
          <p>Track expenses, understand your spending, and stay in control.</p>
        </div>
        <div className="welcome-icon">
          <Wallet size={48} />
        </div>
      </section>

      {error && <div className="error-message">{error}</div>}

      <section className="stats-grid">
        <article className="stat-card">
          <div className="stat-icon purple">
            <Wallet />
          </div>
          <p>Monthly Spending</p>
          <h2>{money(summary.total_spending)}</h2>
        </article>

        <article className="stat-card">
          <div className="stat-icon blue">
            <Receipt />
          </div>
          <p>Total Transactions</p>
          <h2>{summary.transaction_count}</h2>
        </article>

        <article className="stat-card">
          <div className="stat-icon green">
            <TrendingUp />
          </div>
          <p>Average Expense</p>
          <h2>{money(summary.average_transaction)}</h2>
        </article>
      </section>

      <section className="content-grid">
        <article className="panel form-panel">
          <div className="panel-heading">
            <h2>{editingId ? "Edit Expense" : "Add New Expense"}</h2>
            <Plus size={20} />
          </div>

          <form onSubmit={submitExpense}>
            <label>Description</label>
            <input
              required
              maxLength={120}
              placeholder="e.g. Grocery shopping"
              value={form.description}
              onChange={(e) =>
                setForm({ ...form, description: e.target.value })
              }
            />

            <label>Amount (PKR)</label>
            <input
              required
              type="number"
              min="0.01"
              max="100000000"
              step="0.01"
              placeholder="Enter amount"
              value={form.amount}
              onChange={(e) =>
                setForm({ ...form, amount: e.target.value })
              }
            />

            <label>Category</label>
            <select
              value={form.category}
              onChange={(e) =>
                setForm({ ...form, category: e.target.value })
              }
            >
              {CATEGORIES.map((category) => (
                <option key={category}>{category}</option>
              ))}
            </select>

            <label>Date</label>
            <input
              required
              type="date"
              value={form.expense_date}
              onChange={(e) =>
                setForm({ ...form, expense_date: e.target.value })
              }
            />

            <button className="primary-btn" type="submit">
              {editingId ? "Update Expense" : "Add Expense"}
            </button>

            {editingId && (
              <button
                className="secondary-btn"
                type="button"
                onClick={resetForm}
              >
                Cancel Editing
              </button>
            )}
          </form>
        </article>

        <article className="panel chart-panel">
          <div className="panel-heading">
            <div>
              <h2>Spending Breakdown</h2>
              <p>Monthly category overview</p>
            </div>
          </div>

          {Object.keys(summary.category_breakdown).length ? (
            <Bar
              data={chartData}
              options={{
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                  legend: { display: false },
                },
                scales: {
                  y: { beginAtZero: true },
                },
              }}
            />
          ) : (
            <div className="empty-chart">
              No spending data available for this month.
            </div>
          )}
        </article>
      </section>

      <section className="panel transactions">
        <div className="panel-heading">
          <div>
            <h2>Recent Transactions</h2>
            <p>View and manage your expenses</p>
          </div>
          <span className="transaction-count">
            {expenses.length} records
          </span>
        </div>

        <div className="filters">
          <div className="search-box">
            <Search size={18} />
            <input
              placeholder="Search expenses..."
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </div>

          <select
            value={selectedCategory}
            onChange={(e) => setSelectedCategory(e.target.value)}
          >
            <option value="All">All Categories</option>
            {CATEGORIES.map((category) => (
              <option key={category}>{category}</option>
            ))}
          </select>

          <input
            type="month"
            value={month}
            onChange={(e) => setMonth(e.target.value)}
          />
        </div>

        {loading ? (
          <p className="empty-state">Loading expenses...</p>
        ) : expenses.length === 0 ? (
          <p className="empty-state">
            No expenses found. Add your first transaction!
          </p>
        ) : (
          <div className="table-wrapper">
            <table>
              <thead>
                <tr>
                  <th>Description</th>
                  <th>Category</th>
                  <th>Date</th>
                  <th>Amount</th>
                  <th>Actions</th>
                </tr>
              </thead>

              <tbody>
                {expenses.map((expense) => (
                  <tr key={expense.id}>
                    <td>{expense.description}</td>
                    <td>
                      <span className="category-badge">
                        {expense.category}
                      </span>
                    </td>
                    <td>{expense.expense_date}</td>
                    <td className="amount">
                      {money(expense.amount)}
                    </td>
                    <td>
                      <div className="actions">
                        <button
                          className="edit-btn"
                          onClick={() => editExpense(expense)}
                        >
                          Edit
                        </button>

                        <button
                          className="delete-btn"
                          onClick={() => deleteExpense(expense.id)}
                          aria-label={`Delete ${expense.description}`}
                        >
                          <Trash2 size={17} />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      <footer>
        <p>ExpenseFlow © 2026 · Smart Personal Finance Management</p>
      </footer>
    </main>
  );
}
