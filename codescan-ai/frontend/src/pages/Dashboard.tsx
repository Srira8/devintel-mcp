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

export default function Dashboard() {
  const navigate = useNavigate();
  const [reviews, setReviews] = useState<Review[]>([]);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!localStorage.getItem("token")) {
      navigate("/login");
      return;
    }
    api
      .get<Review[]>("/auth/reviews")
      .then((res) => setReviews(res.data))
      .catch(() => {
        setError("Failed to load reviews. Please log in again.");
        localStorage.removeItem("token");
        navigate("/login");
      });
  }, [navigate]);

  function handleLogout() {
    localStorage.removeItem("token");
    navigate("/login");
  }

  return (
    <div>
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
        <h2>CodeScan AI — Reviews</h2>
        <button onClick={handleLogout}>Logout</button>
      </div>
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
