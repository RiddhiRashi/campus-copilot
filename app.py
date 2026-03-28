import os
from flask import Flask, request, render_template_string
from google.genai import Client

app = Flask(__name__)

HTML = """
<!doctype html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Campus Copilot</title>
    <style>
        * {
            box-sizing: border-box;
        }

        :root {
            --bg1: #0f172a;
            --bg2: #1e293b;
            --accent: #8b5cf6;
            --accent2: #06b6d4;
            --card: rgba(255, 255, 255, 0.10);
            --border: rgba(255, 255, 255, 0.18);
            --text: #f8fafc;
            --muted: #cbd5e1;
            --light-card: rgba(255,255,255,0.95);
            --dark: #0f172a;
        }

        body {
            margin: 0;
            font-family: Inter, Arial, sans-serif;
            background:
                radial-gradient(circle at top left, rgba(139,92,246,0.35), transparent 30%),
                radial-gradient(circle at top right, rgba(6,182,212,0.28), transparent 28%),
                linear-gradient(135deg, var(--bg1), var(--bg2));
            color: var(--text);
            min-height: 100vh;
        }

        .container {
            max-width: 1180px;
            margin: 0 auto;
            padding: 28px 20px 60px;
        }

        .navbar {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 34px;
            padding: 14px 18px;
            border-radius: 18px;
            background: rgba(255,255,255,0.08);
            border: 1px solid rgba(255,255,255,0.12);
            backdrop-filter: blur(12px);
        }

        .brand {
            font-size: 20px;
            font-weight: 800;
            letter-spacing: 0.3px;
        }

        .brand span {
            background: linear-gradient(90deg, #c084fc, #67e8f9);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .nav-tag {
            font-size: 13px;
            color: var(--muted);
        }

        .hero {
            display: grid;
            grid-template-columns: 1.2fr 0.8fr;
            gap: 26px;
            align-items: stretch;
            margin-bottom: 28px;
        }

        .hero-left,
        .hero-right {
            border-radius: 28px;
            padding: 30px;
            background: rgba(255,255,255,0.09);
            border: 1px solid rgba(255,255,255,0.14);
            backdrop-filter: blur(16px);
            box-shadow: 0 20px 50px rgba(0,0,0,0.18);
        }

        .mini-badge {
            display: inline-flex;
            align-items: center;
            gap: 8px;
            padding: 8px 14px;
            border-radius: 999px;
            background: rgba(255,255,255,0.10);
            border: 1px solid rgba(255,255,255,0.14);
            color: #e9d5ff;
            font-size: 13px;
            margin-bottom: 18px;
        }

        h1 {
            margin: 0;
            font-size: 58px;
            line-height: 1.02;
            letter-spacing: -1.8px;
        }

        .gradient-text {
            background: linear-gradient(90deg, #c084fc, #67e8f9);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }

        .hero-desc {
            margin-top: 18px;
            font-size: 18px;
            line-height: 1.75;
            color: var(--muted);
            max-width: 90%;
        }

        .hero-points {
            margin-top: 22px;
            display: flex;
            flex-wrap: wrap;
            gap: 12px;
        }

        .pill {
            padding: 10px 14px;
            border-radius: 999px;
            background: rgba(255,255,255,0.09);
            border: 1px solid rgba(255,255,255,0.12);
            font-size: 14px;
            color: #e2e8f0;
        }

        .stat-card {
            display: grid;
            gap: 16px;
        }

        .stat-box {
            background: rgba(255,255,255,0.10);
            border: 1px solid rgba(255,255,255,0.14);
            border-radius: 22px;
            padding: 18px;
        }

        .stat-label {
            font-size: 13px;
            color: #cbd5e1;
            margin-bottom: 8px;
        }

        .stat-value {
            font-size: 24px;
            font-weight: 800;
        }

        .main-grid {
            display: grid;
            grid-template-columns: 1.1fr 0.9fr;
            gap: 24px;
            margin-top: 10px;
        }

        .card {
            background: var(--light-card);
            color: #0f172a;
            border-radius: 28px;
            padding: 26px;
            box-shadow: 0 18px 40px rgba(0,0,0,0.18);
        }

        .card h2 {
            margin: 0 0 8px;
            font-size: 24px;
        }

        .card p {
            margin: 0 0 14px;
            color: #475569;
            line-height: 1.7;
        }

        textarea {
            width: 100%;
            min-height: 220px;
            resize: vertical;
            border-radius: 20px;
            border: 1px solid #dbe3ef;
            padding: 18px;
            font-size: 16px;
            line-height: 1.7;
            background: #f8fafc;
            outline: none;
            transition: 0.2s ease;
        }

        textarea:focus {
            border-color: #8b5cf6;
            box-shadow: 0 0 0 5px rgba(139,92,246,0.10);
            background: white;
        }

        .actions {
            margin-top: 16px;
            display: flex;
            gap: 12px;
            flex-wrap: wrap;
        }

        button {
            border: none;
            cursor: pointer;
            font-weight: 700;
            font-size: 15px;
            transition: transform 0.15s ease, opacity 0.15s ease;
        }

        button:hover {
            transform: translateY(-1px);
            opacity: 0.96;
        }

        .primary-btn {
            padding: 14px 20px;
            border-radius: 16px;
            color: white;
            background: linear-gradient(90deg, #7c3aed, #06b6d4);
            box-shadow: 0 12px 24px rgba(124,58,237,0.22);
        }

        .ghost-btn {
            padding: 12px 16px;
            border-radius: 14px;
            color: #0f172a;
            background: #eef2ff;
            border: 1px solid #dbeafe;
        }

        .feature-list {
            display: grid;
            gap: 14px;
            margin-top: 18px;
        }

        .feature-item {
            padding: 16px;
            border-radius: 18px;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
        }

        .feature-title {
            font-weight: 700;
            margin-bottom: 6px;
        }

        .feature-text {
            color: #475569;
            line-height: 1.6;
            font-size: 14px;
        }

        .examples {
            margin-top: 18px;
            display: grid;
            gap: 14px;
        }

        .example {
            padding: 16px;
            border-radius: 18px;
            background: #f8fafc;
            border: 1px solid #e2e8f0;
        }

        .example strong {
            display: inline-block;
            margin-bottom: 6px;
        }

        .example-text {
            color: #475569;
            line-height: 1.65;
            font-size: 14px;
        }

        .response-card {
            margin-top: 26px;
            background: rgba(255,255,255,0.98);
            color: #0f172a;
            border-radius: 28px;
            padding: 28px;
            box-shadow: 0 18px 40px rgba(0,0,0,0.18);
        }

        .response-card h3 {
            margin-top: 0;
            font-size: 24px;
        }

        .response-content {
            white-space: pre-wrap;
            line-height: 1.85;
            color: #1e293b;
        }

        .error-box {
            margin-top: 22px;
            border-radius: 22px;
            padding: 18px;
            background: rgba(127, 29, 29, 0.22);
            border: 1px solid rgba(254, 202, 202, 0.25);
            color: #fee2e2;
            line-height: 1.7;
        }

        .footer {
            margin-top: 32px;
            text-align: center;
            color: #cbd5e1;
            font-size: 14px;
        }

        @media (max-width: 980px) {
            .hero,
            .main-grid {
                grid-template-columns: 1fr;
            }

            h1 {
                font-size: 42px;
            }

            .hero-desc {
                max-width: 100%;
                font-size: 16px;
            }
        }
    </style>
    <script>
        function fillPrompt(text) {
            document.getElementById("prompt").value = text;
        }
    </script>
</head>
<body>
    <div class="container">
        <div class="navbar">
            <div class="brand">Campus <span>Copilot</span></div>
            <div class="nav-tag">Gemini-powered student productivity agent</div>
        </div>

        <section class="hero">
            <div class="hero-left">
                <div class="mini-badge">⚡ Built for students, projects, and growth</div>
                <h1>
                    Your <span class="gradient-text">AI Student Copilot</span><br>
                    for ideas, planning, and momentum
                </h1>
                <div class="hero-desc">
                    Campus Copilot helps college students generate project ideas, plan study goals,
                    build learning roadmaps, and write polished bios — through one clean AI interface.
                </div>
                <div class="hero-points">
                    <div class="pill">Project Ideas</div>
                    <div class="pill">Study Plans</div>
                    <div class="pill">Learning Roadmaps</div>
                    <div class="pill">Professional Bios</div>
                </div>
            </div>

            <div class="hero-right">
                <div class="stat-card">
                    <div class="stat-box">
                        <div class="stat-label">Made for</div>
                        <div class="stat-value">Students & Hackathon Builders</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-label">Powered by</div>
                        <div class="stat-value">Gemini API</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-label">Best for</div>
                        <div class="stat-value">Fast, structured, useful outputs</div>
                    </div>
                </div>
            </div>
        </section>

        <section class="main-grid">
            <div class="card">
                <h2>Ask Campus Copilot</h2>
                <p>Tell the agent about your year, interests, and goals. The more context you give, the better the response.</p>

                <form method="post">
                    <textarea id="prompt" name="prompt" placeholder="Example: I am a 2nd year BTech student interested in AI and UI/UX design. Give me 3 project ideas, a 7-day study plan, and a short professional bio.">{{ prompt }}</textarea>

                    <div class="actions">
                        <button class="primary-btn" type="submit">Generate Response</button>
                    </div>
                </form>

                <div class="feature-list">
                    <div class="feature-item">
                        <div class="feature-title">Personalized Output</div>
                        <div class="feature-text">Responses are shaped around the student’s background, interests, and goals.</div>
                    </div>
                    <div class="feature-item">
                        <div class="feature-title">Structured Responses</div>
                        <div class="feature-text">The assistant gives organized answers for easier understanding and immediate action.</div>
                    </div>
                    <div class="feature-item">
                        <div class="feature-title">Fast Decision Support</div>
                        <div class="feature-text">Useful for picking ideas, planning the week, or drafting polished bios quickly.</div>
                    </div>
                </div>
            </div>

            <div class="card">
                <h2>Try Quick Examples</h2>
                <p>Use one of these prompts to test the experience instantly.</p>

                <div class="examples">
                    <div class="example">
                        <strong>Project Builder</strong>
                        <div class="example-text">
                            I am a 2nd year BTech student interested in AI and design. Give me 3 unique project ideas and a short bio.
                        </div>
                        <div class="actions">
                            <button class="ghost-btn" type="button" onclick="fillPrompt('I am a 2nd year BTech student interested in AI and design. Give me 3 unique project ideas and a short bio.')">Use This Prompt</button>
                        </div>
                    </div>

                    <div class="example">
                        <strong>Study Planner</strong>
                        <div class="example-text">
                            Make a 7-day study plan for a beginner learning Python, AI basics, and communication skills.
                        </div>
                        <div class="actions">
                            <button class="ghost-btn" type="button" onclick="fillPrompt('Make a 7-day study plan for a beginner learning Python, AI basics, and communication skills.')">Use This Prompt</button>
                        </div>
                    </div>

                    <div class="example">
                        <strong>Portfolio Bio</strong>
                        <div class="example-text">
                            Write a short professional bio for a BTech student interested in hackathons, AI, UI/UX, and innovation.
                        </div>
                        <div class="actions">
                            <button class="ghost-btn" type="button" onclick="fillPrompt('Write a short professional bio for a BTech student interested in hackathons, AI, UI/UX, and innovation.')">Use This Prompt</button>
                        </div>
                    </div>
                </div>
            </div>
        </section>

        {% if response %}
        <section class="response-card">
            <h3>Generated Response</h3>
            <div class="response-content">{{ response }}</div>
        </section>
        {% endif %}

        {% if error %}
        <div class="error-box">
            <strong>Error:</strong><br>
            {{ error }}
        </div>
        {% endif %}

        <div class="footer">
            Campus Copilot • Built with Flask + Gemini API
        </div>
    </div>
</body>
</html>
"""

SYSTEM_PROMPT = """
You are Campus Copilot, a helpful AI assistant for college students.

Help with:
- project ideas
- study plans
- short bios
- learning roadmaps

Keep the answer:
- structured
- practical
- beginner-friendly
- personalized

Use headings where useful and end with a short 'Next Step'.
"""

@app.route("/", methods=["GET", "POST"])
def home():
    response = ""
    error = ""
    prompt = ""

    if request.method == "POST":
        prompt = request.form.get("prompt", "").strip()
        api_key = os.getenv("GOOGLE_API_KEY")

        if not api_key:
            error = "GOOGLE_API_KEY is missing. Set it in your terminal first."
        elif not prompt:
            error = "Please enter a prompt."
        else:
            try:
                client = Client(api_key=api_key)
                final_prompt = f"{SYSTEM_PROMPT}\\n\\nUser request:\\n{prompt}"
                result = client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=final_prompt
                )
                response = result.text if getattr(result, "text", None) else str(result)
            except Exception as e:
                error = f"Gemini error: {e}"

    return render_template_string(HTML, response=response, error=error, prompt=prompt)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)
