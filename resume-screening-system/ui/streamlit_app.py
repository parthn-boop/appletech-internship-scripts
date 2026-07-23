import streamlit as st
import streamlit.components.v1 as components
import requests

st.set_page_config(page_title="Resume Screening System", layout="wide")


def inject_animated_background():
    """
    Injects a full-page animated background (glowing nodes, floating color
    orbs, mouse-reactive particle network) behind the Streamlit app, plus a
    dramatic splash screen with animated gradient text that plays once per
    browser tab session before fading into the real app.

    This runs inside a hidden 0-height component, but reaches into the parent
    page (window.parent.document) to attach everything there — that's the
    only way to get a persistent full-screen animation in Streamlit, since
    components normally render inside their own small iframe.
    """
    components.html(
        """
        <script>
        const parentDoc = window.parent.document;

        if (!parentDoc.getElementById('animated-bg-canvas')) {
            const canvas = parentDoc.createElement('canvas');
            canvas.id = 'animated-bg-canvas';
            canvas.style.position = 'fixed';
            canvas.style.top = '0';
            canvas.style.left = '0';
            canvas.style.width = '100vw';
            canvas.style.height = '100vh';
            canvas.style.zIndex = '-1';
            canvas.style.pointerEvents = 'none';
            parentDoc.body.appendChild(canvas);

            // Make Streamlit's own background layers transparent so the canvas shows through
            const style = parentDoc.createElement('style');
            style.innerHTML = `
                .stApp,
                [data-testid="stAppViewContainer"],
                [data-testid="stHeader"],
                [data-testid="stMain"],
                [data-testid="stBottomBlockContainer"],
                [data-testid="stToolbar"] {
                    background: transparent !important;
                    background-color: transparent !important;
                }
                body { background: #05060f; }

                @keyframes introGradientShift {
                    0%   { background-position: 0% 50%; }
                    50%  { background-position: 100% 50%; }
                    100% { background-position: 0% 50%; }
                }
                @keyframes introPulseRing {
                    0%   { transform: scale(0.85); opacity: 0.55; }
                    50%  { transform: scale(1.15); opacity: 0.15; }
                    100% { transform: scale(0.85); opacity: 0.55; }
                }
                @keyframes introBlink {
                    0%, 45% { opacity: 1; }
                    50%, 100% { opacity: 0; }
                }
                #intro-title {
                    background: linear-gradient(90deg, #7ffcff, #7b9bff, #c07bff, #7ffcff);
                    background-size: 300% 300%;
                    -webkit-background-clip: text;
                    background-clip: text;
                    color: transparent;
                    animation: introGradientShift 4s ease infinite;
                }
                #intro-ring {
                    animation: introPulseRing 2.4s ease-in-out infinite;
                }
                #intro-cursor {
                    animation: introBlink 0.9s step-start infinite;
                }
            `;
            parentDoc.head.appendChild(style);

            // ---- Intro splash: plays once per browser tab session ----
            if (!window.parent.sessionStorage.getItem('introShown')) {
                window.parent.sessionStorage.setItem('introShown', 'true');

                const overlay = parentDoc.createElement('div');
                overlay.id = 'app-intro-overlay';
                Object.assign(overlay.style, {
                    position: 'fixed', top: '0', left: '0',
                    width: '100vw', height: '100vh', zIndex: '9999',
                    display: 'flex', flexDirection: 'column',
                    alignItems: 'center', justifyContent: 'center',
                    background: 'radial-gradient(circle at 50% 45%, rgba(15,18,35,0.96), rgba(3,4,10,0.99))',
                    transition: 'opacity 1.3s ease, transform 1.3s ease',
                    opacity: '0',
                });

                overlay.innerHTML = `
                    <div id="intro-ring" style="
                        position: absolute;
                        width: 260px; height: 260px; border-radius: 50%;
                        border: 1px solid rgba(130,170,255,0.5);
                        box-shadow: 0 0 60px rgba(120,150,255,0.35), inset 0 0 40px rgba(120,150,255,0.2);
                    "></div>
                    <div id="intro-title" style="
                        font-size: 2.4rem;
                        font-weight: 800;
                        text-align: center;
                        letter-spacing: 0.5px;
                        opacity: 0;
                        transition: opacity 1s ease;
                        z-index: 1;
                        padding: 0 20px;
                    ">
                        AI-Powered Resume Screening
                    </div>
                    <div style="
                        margin-top: 16px;
                        font-size: 1.05rem;
                        color: #9fb8ff;
                        opacity: 0;
                        transition: opacity 1s ease 0.3s;
                        z-index: 1;
                        font-family: monospace;
                    " id="intro-subtitle-wrap">
                        <span id="intro-subtitle"></span><span id="intro-cursor">▍</span>
                    </div>
                `;
                parentDoc.body.appendChild(overlay);

                requestAnimationFrame(() => {
                    overlay.style.opacity = '1';
                    parentDoc.getElementById('intro-title').style.opacity = '1';
                    parentDoc.getElementById('intro-subtitle-wrap').style.opacity = '1';
                });

                // Typewriter effect for the subtitle
                const subtitleText = 'Parsing resumes. Ranking talent. Powered by AI.';
                const subtitleEl = parentDoc.getElementById('intro-subtitle');
                let charIndex = 0;
                const typeInterval = setInterval(() => {
                    if (subtitleEl && charIndex < subtitleText.length) {
                        subtitleEl.textContent += subtitleText[charIndex];
                        charIndex++;
                    } else {
                        clearInterval(typeInterval);
                    }
                }, 35);

                // Hold, then fade + zoom out the whole splash
                setTimeout(() => {
                    overlay.style.opacity = '0';
                    overlay.style.transform = 'scale(1.08)';
                    setTimeout(() => overlay.remove(), 1300);
                }, 2900);
            }

            const ctx = canvas.getContext('2d');
            let width, height;
            let mouseX = 0, mouseY = 0;
            let hasMouse = false;

            function resize() {
                width = canvas.width = window.parent.innerWidth;
                height = canvas.height = window.parent.innerHeight;
            }
            resize();
            window.parent.addEventListener('resize', resize);
            window.parent.addEventListener('mousemove', (e) => {
                mouseX = e.clientX;
                mouseY = e.clientY;
                hasMouse = true;
            });

            // Soft glowing color orbs drifting slowly in the background
            const PALETTE = ['120,170,255', '150,120,255', '110,220,255', '180,120,255'];
            const orbs = [];
            for (let i = 0; i < 6; i++) {
                orbs.push({
                    x: Math.random() * width,
                    y: Math.random() * height,
                    r: 140 + Math.random() * 180,
                    vx: (Math.random() - 0.5) * 0.15,
                    vy: (Math.random() - 0.5) * 0.15,
                    color: PALETTE[i % PALETTE.length],
                });
            }

            // Particle network — glowing nodes connected by lines, gently
            // pulled toward the mouse for a subtle interactive feel
            const NUM_PARTICLES = 130;
            const particles = [];
            for (let i = 0; i < NUM_PARTICLES; i++) {
                particles.push({
                    x: Math.random() * width,
                    y: Math.random() * height,
                    z: Math.random(),
                    vx: (Math.random() - 0.5) * 0.3,
                    vy: (Math.random() - 0.5) * 0.3,
                    color: PALETTE[Math.floor(Math.random() * PALETTE.length)],
                });
            }

            let t = 0;

            function draw() {
                t += 0.005;
                ctx.clearRect(0, 0, width, height);

                // Base gradient backdrop, slowly shifting
                const gx = width * (0.5 + 0.15 * Math.sin(t));
                const gy = height * (0.5 + 0.15 * Math.cos(t * 0.8));
                const grad = ctx.createRadialGradient(gx, gy, 0, gx, gy, Math.max(width, height) * 0.8);
                grad.addColorStop(0, '#0b0e1f');
                grad.addColorStop(1, '#05060f');
                ctx.fillStyle = grad;
                ctx.fillRect(0, 0, width, height);

                // Floating glow orbs
                for (const o of orbs) {
                    o.x += o.vx;
                    o.y += o.vy;
                    if (o.x < -o.r) o.x = width + o.r;
                    if (o.x > width + o.r) o.x = -o.r;
                    if (o.y < -o.r) o.y = height + o.r;
                    if (o.y > height + o.r) o.y = -o.r;

                    const orbGrad = ctx.createRadialGradient(o.x, o.y, 0, o.x, o.y, o.r);
                    orbGrad.addColorStop(0, `rgba(${o.color}, 0.12)`);
                    orbGrad.addColorStop(1, `rgba(${o.color}, 0)`);
                    ctx.fillStyle = orbGrad;
                    ctx.beginPath();
                    ctx.arc(o.x, o.y, o.r, 0, Math.PI * 2);
                    ctx.fill();
                }

                // Particles + connecting lines
                for (let i = 0; i < particles.length; i++) {
                    const p = particles[i];

                    if (hasMouse) {
                        const dx = mouseX - p.x;
                        const dy = mouseY - p.y;
                        const dist = Math.sqrt(dx * dx + dy * dy);
                        if (dist < 220) {
                            p.x += dx * 0.0025;
                            p.y += dy * 0.0025;
                        }
                    }

                    p.x += p.vx;
                    p.y += p.vy;
                    if (p.x < 0) p.x = width;
                    if (p.x > width) p.x = 0;
                    if (p.y < 0) p.y = height;
                    if (p.y > height) p.y = 0;

                    const size = 1.2 + p.z * 2.4;
                    const opacity = 0.35 + p.z * 0.65;

                    ctx.save();
                    ctx.shadowBlur = 8;
                    ctx.shadowColor = `rgba(${p.color}, 0.9)`;
                    ctx.beginPath();
                    ctx.arc(p.x, p.y, size, 0, Math.PI * 2);
                    ctx.fillStyle = `rgba(${p.color}, ${opacity})`;
                    ctx.fill();
                    ctx.restore();

                    for (let j = i + 1; j < particles.length; j++) {
                        const q = particles[j];
                        const dx2 = p.x - q.x;
                        const dy2 = p.y - q.y;
                        const dist2 = Math.sqrt(dx2 * dx2 + dy2 * dy2);
                        if (dist2 < 120) {
                            ctx.beginPath();
                            ctx.moveTo(p.x, p.y);
                            ctx.lineTo(q.x, q.y);
                            ctx.strokeStyle = `rgba(${p.color}, ${0.15 * (1 - dist2 / 120)})`;
                            ctx.lineWidth = 1;
                            ctx.stroke();
                        }
                    }
                }

                requestAnimationFrame(draw);
            }
            draw();
        }
        </script>
        """,
        height=0,
    )



inject_animated_background()

# ---------------- Sidebar: backend connection ----------------
st.sidebar.title("Settings")
import os

DEFAULT_API_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:8000")

# Only set the initial value once per session — using a widget "key" like this
# means Streamlit remembers whatever the user typed across reruns (e.g. every
# time a button is clicked), instead of resetting back to the default.
if "api_base_url" not in st.session_state:
    st.session_state.api_base_url = DEFAULT_API_URL

API_BASE_URL = st.sidebar.text_input("FastAPI Backend URL", key="api_base_url")
st.sidebar.caption(
    "Make sure your FastAPI server is running "
    "(`python -m uvicorn app.main:app --reload`) before using this UI."
)

st.title("AI-Powered Resume Screening & Candidate Matching System")

tab_upload, tab_candidates, tab_jobs, tab_match, tab_chat = st.tabs(
    ["📄 Upload Resume", "👥 Candidates", "💼 Jobs", "🎯 Match", "💬 Chat"]
)

# ---------------- Tab 1: Upload Resume ----------------
with tab_upload:
    st.header("Upload a Resume")
    st.write("Accepts PDF, DOCX, or TXT files. The resume will be parsed and indexed automatically.")

    uploaded_file = st.file_uploader("Choose a resume file", type=["pdf", "docx", "txt"])

    if uploaded_file is not None:
        if st.button("Upload & Parse Resume", type="primary"):
            with st.spinner("Uploading and parsing resume... (first upload can take a few minutes while the AI model downloads)"):
                try:
                    files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                    response = requests.post(f"{API_BASE_URL}/resume/upload", files=files, timeout=300)

                    if response.status_code == 201:
                        data = response.json()
                        st.success(data["message"])
                        st.json(data["candidate"])
                    else:
                        st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to the backend. Is the FastAPI server running?")
                except Exception as exc:
                    st.error(f"Unexpected error: {exc}")

# ---------------- Tab 2: Candidates ----------------
with tab_candidates:
    st.header("All Candidates")

    if st.button("Refresh Candidates"):
        st.rerun()

    try:
        response = requests.get(f"{API_BASE_URL}/candidates", timeout=30)
        if response.status_code == 200:
            candidates = response.json()
            if candidates:
                st.dataframe(candidates, use_container_width=True)
            else:
                st.info("No candidates uploaded yet. Go to the Upload Resume tab to add one.")
        else:
            st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
    except requests.exceptions.ConnectionError:
        st.error("Could not connect to the backend. Is the FastAPI server running?")
    except Exception as exc:
        st.error(f"Unexpected error: {exc}")

# ---------------- Tab 3: Jobs ----------------
with tab_jobs:
    st.header("Create a Job Posting")

    with st.form("job_form"):
        title = st.text_input("Job Title", placeholder="e.g. Backend Engineer")
        description = st.text_area(
            "Job Description",
            placeholder="e.g. Looking for a backend engineer skilled in Python, FastAPI, and SQL.",
            height=120,
        )
        required_skills = st.text_input(
            "Required Skills (comma-separated, optional)",
            placeholder="python,fastapi,sql",
        )
        submitted = st.form_submit_button("Create Job", type="primary")

    if submitted:
        if len(title) < 2 or len(description) < 10:
            st.warning("Title must be at least 2 characters and description at least 10 characters.")
        else:
            with st.spinner("Creating job..."):
                try:
                    payload = {
                        "title": title,
                        "description": description,
                        "required_skills": required_skills or None,
                    }
                    response = requests.post(f"{API_BASE_URL}/jobs", json=payload, timeout=30)

                    if response.status_code == 201:
                        data = response.json()
                        st.success(f"Job created with ID: {data['id']}")
                        st.json(data)
                    else:
                        st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to the backend. Is the FastAPI server running?")
                except Exception as exc:
                    st.error(f"Unexpected error: {exc}")

# ---------------- Tab 4: Match ----------------
with tab_match:
    st.header("Match Candidates to a Job")

    job_id = st.number_input("Job ID", min_value=1, step=1)
    top_k = st.slider("Number of top candidates to return", min_value=1, max_value=20, value=5)

    if st.button("Run Match", type="primary"):
        with st.spinner("Ranking candidates..."):
            try:
                payload = {"job_id": int(job_id), "top_k": int(top_k)}
                response = requests.post(f"{API_BASE_URL}/match", json=payload, timeout=180)

                if response.status_code == 200:
                    data = response.json()
                    results = data["results"]
                    if results:
                        st.success(f"Found {len(results)} matching candidate(s) for job {data['job_id']}")
                        st.dataframe(results, use_container_width=True)
                    else:
                        st.info("No candidates found. Upload some resumes first.")
                elif response.status_code == 404:
                    st.error(f"Job with ID {job_id} not found. Create it first in the Jobs tab.")
                else:
                    st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
            except requests.exceptions.ConnectionError:
                st.error("Could not connect to the backend. Is the FastAPI server running?")
            except Exception as exc:
                st.error(f"Unexpected error: {exc}")

# ---------------- Tab 5: Chat ----------------
with tab_chat:
    st.header("Ask a Question About Candidates")
    st.caption("Uses Retrieval-Augmented Generation (RAG) with your local Ollama model.")

    question = st.text_input("Your question", placeholder="e.g. Who has the most Python experience?")
    chat_top_k = st.slider("Number of candidates to consider", min_value=1, max_value=10, value=3)

    if st.button("Ask", type="primary"):
        if not question.strip():
            st.warning("Please enter a question.")
        else:
            with st.spinner("Thinking... (this calls your local Ollama model)"):
                try:
                    payload = {"question": question, "top_k": int(chat_top_k)}
                    response = requests.post(f"{API_BASE_URL}/chat", json=payload, timeout=120)

                    if response.status_code == 200:
                        data = response.json()
                        st.markdown("### Answer")
                        st.write(data["answer"])

                        if data["sources"]:
                            st.markdown("### Candidates Referenced")
                            st.dataframe(data["sources"], use_container_width=True)
                    else:
                        st.error(f"Error {response.status_code}: {response.json().get('detail', 'Unknown error')}")
                except requests.exceptions.ConnectionError:
                    st.error("Could not connect to the backend. Is the FastAPI server running?")
                except Exception as exc:
                    st.error(f"Unexpected error: {exc}")
