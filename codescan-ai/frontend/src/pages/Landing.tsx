import { useEffect } from "react";
import { useNavigate } from "react-router-dom";

const styles: Record<string, React.CSSProperties> = {
  root: {
    fontFamily: "'Inter', 'Segoe UI', sans-serif",
    backgroundColor: "#0d1117",
    color: "#e6edf3",
    minHeight: "100vh",
    margin: 0,
  },

  // Nav
  nav: {
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    padding: "0 2rem",
    height: "64px",
    borderBottom: "1px solid #21262d",
    position: "sticky" as const,
    top: 0,
    backgroundColor: "#0d1117",
    zIndex: 100,
  },
  navLogo: {
    fontSize: "1.25rem",
    fontWeight: 700,
    color: "#58a6ff",
    letterSpacing: "-0.02em",
    textDecoration: "none",
  },
  navButtons: {
    display: "flex",
    gap: "0.75rem",
  },
  btnOutline: {
    padding: "0.45rem 1rem",
    borderRadius: "6px",
    border: "1px solid #30363d",
    background: "transparent",
    color: "#e6edf3",
    fontSize: "0.9rem",
    cursor: "pointer",
    textDecoration: "none",
    display: "inline-flex",
    alignItems: "center",
  },
  btnPrimary: {
    padding: "0.45rem 1rem",
    borderRadius: "6px",
    border: "none",
    background: "#238636",
    color: "#ffffff",
    fontSize: "0.9rem",
    fontWeight: 600,
    cursor: "pointer",
    textDecoration: "none",
    display: "inline-flex",
    alignItems: "center",
  },

  // Hero
  hero: {
    maxWidth: "760px",
    margin: "0 auto",
    padding: "6rem 2rem 5rem",
    textAlign: "center" as const,
  },
  heroHeadline: {
    fontSize: "clamp(2rem, 5vw, 3.25rem)",
    fontWeight: 800,
    lineHeight: 1.15,
    letterSpacing: "-0.03em",
    marginBottom: "1.25rem",
    background: "linear-gradient(135deg, #e6edf3 0%, #58a6ff 100%)",
    WebkitBackgroundClip: "text",
    WebkitTextFillColor: "transparent",
    backgroundClip: "text",
  },
  heroSub: {
    fontSize: "1.15rem",
    color: "#8b949e",
    lineHeight: 1.7,
    maxWidth: "560px",
    margin: "0 auto 2.5rem",
  },
  heroButtons: {
    display: "flex",
    gap: "1rem",
    justifyContent: "center",
    flexWrap: "wrap" as const,
  },
  btnHeroPrimary: {
    padding: "0.75rem 1.75rem",
    borderRadius: "8px",
    border: "none",
    background: "#238636",
    color: "#ffffff",
    fontSize: "1rem",
    fontWeight: 600,
    cursor: "pointer",
    textDecoration: "none",
    display: "inline-flex",
    alignItems: "center",
    transition: "background 0.15s",
  },
  btnHeroSecondary: {
    padding: "0.75rem 1.75rem",
    borderRadius: "8px",
    border: "1px solid #30363d",
    background: "transparent",
    color: "#e6edf3",
    fontSize: "1rem",
    cursor: "pointer",
    textDecoration: "none",
    display: "inline-flex",
    alignItems: "center",
    transition: "border-color 0.15s",
  },

  // How it works
  section: {
    maxWidth: "960px",
    margin: "0 auto",
    padding: "5rem 2rem",
    textAlign: "center" as const,
  },
  sectionTitle: {
    fontSize: "1.85rem",
    fontWeight: 700,
    marginBottom: "0.5rem",
    letterSpacing: "-0.02em",
  },
  sectionSub: {
    color: "#8b949e",
    marginBottom: "3rem",
    fontSize: "1rem",
  },
  stepsGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))",
    gap: "1.5rem",
  },
  stepCard: {
    background: "#161b22",
    border: "1px solid #21262d",
    borderRadius: "12px",
    padding: "2rem 1.5rem",
    textAlign: "left" as const,
  },
  stepNumber: {
    width: "36px",
    height: "36px",
    borderRadius: "50%",
    background: "#1f6feb",
    color: "#fff",
    fontWeight: 700,
    fontSize: "0.95rem",
    display: "flex",
    alignItems: "center",
    justifyContent: "center",
    marginBottom: "1rem",
  },
  stepTitle: {
    fontWeight: 600,
    fontSize: "1.05rem",
    marginBottom: "0.5rem",
  },
  stepDesc: {
    color: "#8b949e",
    fontSize: "0.9rem",
    lineHeight: 1.6,
  },

  // Pricing
  pricingSection: {
    background: "#010409",
    padding: "5rem 2rem",
  },
  pricingInner: {
    maxWidth: "760px",
    margin: "0 auto",
    textAlign: "center" as const,
  },
  pricingGrid: {
    display: "grid",
    gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))",
    gap: "1.5rem",
    marginTop: "3rem",
  },
  pricingCard: {
    background: "#161b22",
    border: "1px solid #21262d",
    borderRadius: "12px",
    padding: "2rem",
    textAlign: "left" as const,
    display: "flex",
    flexDirection: "column" as const,
  },
  pricingCardFeatured: {
    background: "#161b22",
    border: "1px solid #1f6feb",
    borderRadius: "12px",
    padding: "2rem",
    textAlign: "left" as const,
    display: "flex",
    flexDirection: "column" as const,
    position: "relative" as const,
  },
  featuredBadge: {
    position: "absolute" as const,
    top: "-1px",
    right: "1.5rem",
    background: "#1f6feb",
    color: "#fff",
    fontSize: "0.72rem",
    fontWeight: 700,
    padding: "0.2rem 0.65rem",
    borderRadius: "0 0 6px 6px",
    letterSpacing: "0.05em",
    textTransform: "uppercase" as const,
  },
  planName: {
    fontSize: "1rem",
    fontWeight: 600,
    color: "#8b949e",
    textTransform: "uppercase" as const,
    letterSpacing: "0.06em",
    marginBottom: "0.75rem",
  },
  planPrice: {
    fontSize: "2.5rem",
    fontWeight: 800,
    letterSpacing: "-0.03em",
    marginBottom: "0.25rem",
  },
  planPeriod: {
    color: "#8b949e",
    fontSize: "0.9rem",
    marginBottom: "1.5rem",
  },
  planFeatures: {
    listStyle: "none",
    padding: 0,
    margin: "0 0 2rem",
    flexGrow: 1,
  },
  planFeatureItem: {
    display: "flex",
    alignItems: "center",
    gap: "0.5rem",
    padding: "0.4rem 0",
    fontSize: "0.92rem",
    color: "#c9d1d9",
    borderBottom: "1px solid #21262d",
  },
  checkmark: {
    color: "#3fb950",
    fontWeight: 700,
    fontSize: "0.85rem",
    flexShrink: 0,
  },
  btnPlanPrimary: {
    width: "100%",
    padding: "0.7rem",
    borderRadius: "8px",
    border: "none",
    background: "#238636",
    color: "#ffffff",
    fontSize: "0.95rem",
    fontWeight: 600,
    cursor: "pointer",
    textDecoration: "none",
    display: "block",
    textAlign: "center" as const,
    transition: "background 0.15s",
  },
  btnPlanOutline: {
    width: "100%",
    padding: "0.7rem",
    borderRadius: "8px",
    border: "1px solid #30363d",
    background: "transparent",
    color: "#e6edf3",
    fontSize: "0.95rem",
    cursor: "pointer",
    textDecoration: "none",
    display: "block",
    textAlign: "center" as const,
    transition: "border-color 0.15s",
  },

  // Footer
  footer: {
    borderTop: "1px solid #21262d",
    padding: "2rem",
    display: "flex",
    alignItems: "center",
    justifyContent: "space-between",
    flexWrap: "wrap" as const,
    gap: "1rem",
    maxWidth: "960px",
    margin: "0 auto",
  },
  footerText: {
    color: "#8b949e",
    fontSize: "0.875rem",
  },
  footerLinks: {
    display: "flex",
    gap: "1.5rem",
  },
  footerLink: {
    color: "#8b949e",
    fontSize: "0.875rem",
    textDecoration: "none",
  },
};

const steps = [
  {
    title: "Install the GitHub App",
    desc: "Connect CodeScan AI to your repository with one click. No complex configuration needed.",
  },
  {
    title: "Open a Pull Request",
    desc: "Work as you normally would. Push your branch and open a PR against your base branch.",
  },
  {
    title: "Get an AI Code Review",
    desc: "CodeScan AI automatically analyzes your diff and posts a detailed review within seconds.",
  },
];

const freeFeatures = [
  "5 PR reviews per month",
  "GitHub App access",
  "AI-powered reviews",
  "Bug & quality detection",
];

const proFeatures = [
  "Unlimited PR reviews",
  "Everything in Free",
  "Priority support",
  "Faster review processing",
];

export default function Landing() {
  const navigate = useNavigate();

  const scrollToHowItWorks = (e: React.MouseEvent) => {
    e.preventDefault();
    document.getElementById("how-it-works")?.scrollIntoView({ behavior: "smooth" });
  };

  return (
    <div style={styles.root}>
      {/* Nav */}
      <nav style={styles.nav}>
        <span style={styles.navLogo}>CodeScan AI</span>
        <div style={styles.navButtons}>
          <a href="/login" style={styles.btnOutline}>Sign In</a>
          <a href="/register" style={styles.btnPrimary}>Get Started</a>
        </div>
      </nav>

      {/* Hero */}
      <section style={styles.hero}>
        <h1 style={styles.heroHeadline}>AI Code Reviews on Every Pull Request</h1>
        <p style={styles.heroSub}>
          CodeScan AI automatically reviews your GitHub PRs using Claude. Catch bugs, improve code quality, and ship faster.
        </p>
        <div style={styles.heroButtons}>
          <a href="/register" style={styles.btnHeroPrimary}>Get Started Free</a>
          <a href="#how-it-works" style={styles.btnHeroSecondary} onClick={scrollToHowItWorks}>
            See How It Works
          </a>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" style={{ ...styles.section, background: "#010409" }}>
        <h2 style={styles.sectionTitle}>How It Works</h2>
        <p style={styles.sectionSub}>Set up in minutes. Reviews start immediately.</p>
        <div style={styles.stepsGrid}>
          {steps.map((step, i) => (
            <div key={i} style={styles.stepCard}>
              <div style={styles.stepNumber}>{i + 1}</div>
              <div style={styles.stepTitle}>{step.title}</div>
              <div style={styles.stepDesc}>{step.desc}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Pricing */}
      <div style={styles.pricingSection}>
        <div style={styles.pricingInner}>
          <h2 style={styles.sectionTitle}>Simple, Transparent Pricing</h2>
          <p style={styles.sectionSub}>Start free. Upgrade when you're ready.</p>
          <div style={styles.pricingGrid}>
            {/* Free card */}
            <div style={styles.pricingCard}>
              <div style={styles.planName}>Free</div>
              <div style={styles.planPrice}>$0</div>
              <div style={styles.planPeriod}>per month</div>
              <ul style={styles.planFeatures}>
                {freeFeatures.map((f) => (
                  <li key={f} style={styles.planFeatureItem}>
                    <span style={styles.checkmark}>✓</span> {f}
                  </li>
                ))}
              </ul>
              <a href="/register" style={styles.btnPlanOutline}>Get Started</a>
            </div>

            {/* Pro card */}
            <div style={styles.pricingCardFeatured}>
              <div style={styles.featuredBadge}>Popular</div>
              <div style={styles.planName}>Pro</div>
              <div style={styles.planPrice}>$10</div>
              <div style={styles.planPeriod}>per month</div>
              <ul style={styles.planFeatures}>
                {proFeatures.map((f) => (
                  <li key={f} style={styles.planFeatureItem}>
                    <span style={styles.checkmark}>✓</span> {f}
                  </li>
                ))}
              </ul>
              <a href="/register" style={styles.btnPlanPrimary}>Upgrade to Pro</a>
            </div>
          </div>
        </div>
      </div>

      {/* Footer */}
      <footer>
        <div style={styles.footer}>
          <span style={styles.footerText}>Built with Claude by CodeScan AI</span>
          <div style={styles.footerLinks}>
            <a href="/login" style={styles.footerLink}>Sign In</a>
            <a href="/register" style={styles.footerLink}>Register</a>
          </div>
        </div>
      </footer>
    </div>
  );
}
