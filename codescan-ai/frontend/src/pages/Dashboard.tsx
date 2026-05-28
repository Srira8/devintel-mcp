import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../api";

interface Review {
  id: number;
  repo_full_name: string;
  pr_number: number;
  pr_title: string | null;
  review_text: string;
  created_at: string;
}

interface UserInfo {
  id: number;
  email: string;
  subscription_tier: string;
  review_count: number;
}

export default function Dashboard() {
  const navigate = useNavigate();
  const [reviews, setReviews] = useState<Review[]>([]);
  const [user, setUser] = useState<UserInfo | null>(null);
  const [error, setError] = useState("");
  const [upgrading, setUpgrading] = useState(false);

  useEffect(() => {
    if (!localStorage.getItem("token")) {
      navigate("/login");
      return;
    }

    Promise.all([
      api.get<UserInfo>("/me"),
      api.get<Review[]>("/auth/reviews"),
    ])
      .then(([meRes, reviewsRes]) => {
        setUser(meRes.data);
        setReviews(reviewsRes.data);
      })
      .catch(() => {
        setError("Failed to load data. Please log in again.");
        localStorage.removeItem("token");
        navigate("/login");
      });
  }, [navigate]);

  function handleLogout() {
    localStorage.removeItem("token");
    navigate("/login");
  }

  async function handleUpgrade() {
    setUpgrading(true);
    try {
      const res = await api.post<{ checkout_url: string }>("/stripe/checkout");
      window.location.href = res.data.checkout_url;
    } catch {
      setError("Failed to start checkout. Please try again.");
      setUpgrading(false);
    }
  }

  const reviewsThisMonth = reviews.filter((r) => {
    const d = new Date(r.created_at);
    const now = new Date();
    return d.getMonth() === now.getMonth() && d.getFullYear() === now.getFullYear();
  }).length;

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>CodeScan AI — Reviews</h2>
        <button onClick={handleLogout}>Logout</button>
      </div>

      {user && (
        <div
          style={{
            border: "1px solid #ddd",
            borderRadius: "6px",
            padding: "16px",
            marginBottom: "24px",
            background: "#fafafa",
            display: "flex",
            alignItems: "center",
            gap: "16px",
            flexWrap: "wrap",
          }}
        >
          <div>
            <div style={{ fontWeight: 600 }}>{user.email}</div>
            <div style={{ fontSize: "13px", color: "#666", marginTop: "4px" }}>
              Reviews this month: <strong>{reviewsThisMonth}</strong>
              {user.subscription_tier === "free" && " / 5"}
            </div>
          </div>

          {user.subscription_tier === "pro" ? (
            <span
              style={{
                background: "#22c55e",
                color: "#fff",
                borderRadius: "4px",
                padding: "4px 10px",
                fontSize: "13px",
                fontWeight: 600,
              }}
            >
              Pro Plan ✓
            </span>
          ) : (
            <button
              onClick={handleUpgrade}
              disabled={upgrading}
              style={{
                background: "#6366f1",
                color: "#fff",
                border: "none",
                borderRadius: "4px",
                padding: "8px 16px",
                cursor: upgrading ? "not-allowed" : "pointer",
                fontWeight: 600,
                opacity: upgrading ? 0.7 : 1,
              }}
            >
              {upgrading ? "Redirecting…" : "Upgrade to Pro"}
            </button>
          )}
        </div>
      )}

      {error && <p style={{ color: "red" }}>{error}</p>}

      {reviews.length === 0 ? (
        <p>No reviews yet. Reviews will appear here after a PR is opened on an installed repo.</p>
      ) : (
        reviews.map((r) => (
          <div
            key={r.id}
            style={{ border: "1px solid #ccc", padding: "16px", marginBottom: "16px", borderRadius: "4px" }}
          >
            <strong>{r.repo_full_name}</strong> — PR #{r.pr_number}
            {r.pr_title && <span> · {r.pr_title}</span>}
            <br />
            <small>{new Date(r.created_at).toLocaleString()}</small>
            <pre style={{ whiteSpace: "pre-wrap", marginTop: "8px", background: "#f5f5f5", padding: "8px" }}>
              {r.review_text}
            </pre>
          </div>
        ))
      )}
    </div>
  );
}
