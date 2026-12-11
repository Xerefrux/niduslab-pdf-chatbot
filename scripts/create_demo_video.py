from __future__ import annotations

import json
import subprocess
import tempfile
import time
import wave
from pathlib import Path

import httpx
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "demo" / "NidusLab_PDF_Chatbot_Demo.mp4"
API = "http://127.0.0.1:8765"

SEGMENTS = [
    ("intro", "This is the NidusLab PDF chatbot. It is built with Python and FastAPI and answers questions from the supplied Machine Learning Essentials book only. The assessment focuses on four things that simple text retrieval often misses: tables, diagrams, numerical calculations, and unsupported questions. The interface displays the answer together with its source pages and labels."),
    ("design", "The book contains forty eight pages, fifteen tables and eighteen figures. During indexing, PyMuPDF extracts the text page by page. Tables, figures and formulas are also represented as separate structured records. Table rows remain together with their column names. Each figure has a saved visual description, caption, section and page, so figure facts can be found without a vision model at question time."),
    ("table", "First, the assessment asks which algorithms are slow to scale to big data. The answer comes from Table A point one point one, specifically its Scales to big data column. The rows show that k nearest neighbours and kernel support vector machines are marked slow. The application keeps the table structure intact and lets the reviewer open the cited table to inspect its columns and rows."),
    ("figure", "Next is the loan decision tree. The applicant's income is above forty thousand, so the path follows the yes branch to the debt ratio question. A ratio of zero point five is above the tree's zero point four five threshold. That branch ends at Reject. The answer is generated from the saved description of Figure seven point one point one and cites physical PDF page thirty three."),
    ("calculation", "The third question asks for the predicted price of a seventy square metre house aged five years. The book's model is forty plus two point one times area, minus one point five times age, in thousands of dollars. Python evaluates forty plus one hundred forty seven minus seven point five, giving one hundred seventy nine point five thousand dollars. The final prediction is one hundred seventy nine thousand five hundred dollars."),
    ("abstain", "The chatbot must not answer from general knowledge. When asked for the current weather in Dhaka, the reference book has no answer. The system therefore says it does not know and returns an empty source list. A coverage check helps stop a weakly similar search result from being presented as evidence."),
    ("architecture", "The retrieval index uses word and character TF IDF vectors with cosine similarity, stored as a local sparse matrix. The current index contains one hundred thirty three chunks and thirty one thousand three hundred twenty sparse features. For calculations, dedicated Python handlers evaluate the formulas. The application can use Gemini to phrase supported answers from retrieved book context. The applicant later configured a key and manually ran the app in Gemini mode. The twenty five question benchmark and thirty one unit and API tests were recorded separately; the twenty five question result is not a Gemini benchmark. TF IDF is a lexical retrieval method, not a neural sentence embedding model."),
]

QUESTIONS = {
    "table": "Which algorithms are slow to scale to big data?",
    "figure": "Loan tree: income above 40k, debt ratio 0.5. Approve?",
    "calculation": "House-price model: 70 m², 5 years old. Price?",
    "abstain": "What is the current weather in Dhaka?",
}


def synthesize_audio(temp: Path) -> tuple[Path, list[float]]:
    wavs: list[Path] = []
    durations: list[float] = []
    for key, text in SEGMENTS:
        target = temp / f"{key}.wav"
        subprocess.run(["espeak", "-v", "en-us", "-s", "138", "-a", "165", "-w", str(target), text], check=True)
        with wave.open(str(target), "rb") as handle:
            duration = handle.getnframes() / float(handle.getframerate())
        wavs.append(target)
        durations.append(duration)
    concat = temp / "audio_concat.txt"
    concat.write_text("\n".join(f"file '{p.as_posix()}'" for p in wavs), encoding="utf-8")
    audio = temp / "narration.wav"
    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat), "-c:a", "pcm_s16le", str(audio)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return audio, durations


def load_live_snapshots() -> dict:
    with httpx.Client(base_url=API, timeout=30) as client:
        health = client.get("/health").raise_for_status().json()
        if health.get("status") != "ok":
            raise RuntimeError(f"API is not ready: {health}")
        answers = {}
        for key, question in QUESTIONS.items():
            payload = client.post("/ask", json={"question": question}).raise_for_status().json()
            answers[question] = payload
        sources = {}
        for payload in answers.values():
            for source in payload.get("sources", []):
                if source.get("label") and source["type"] in {"table", "figure"}:
                    path = f"/source/{source['type']}/{source['label'].replace(' ', '%20')}"
                    detail = client.get(path).raise_for_status().json()
                    sources[f"{source['type']}/{source['label']}"] = detail
        return {"health": health, "answers": answers, "sources": sources}


def build_overview_slide() -> str:
    return """
    <style>
      * { box-sizing: border-box; }
      body { margin: 0; background: #f4f2ed; color: #202a33; font-family: Inter, ui-sans-serif, system-ui, sans-serif; }
      main { min-height: 100vh; padding: 64px 76px; }
      h1 { max-width: 920px; margin: 0 0 16px; color: #1f3447; font: 500 46px/1.08 Georgia, serif; }
      p { max-width: 850px; margin: 0; color: #4d5b67; font-size: 17px; line-height: 1.6; }
      .columns { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; margin-top: 34px; }
      section { padding: 23px 25px; border: 1px solid #d9ddd9; border-radius: 10px; background: #fffefa; }
      h2 { margin: 0 0 14px; color: #253b4e; font: 500 24px/1.2 Georgia, serif; }
      ul { margin: 0; padding-left: 20px; color: #40515e; font-size: 16px; line-height: 1.9; }
      .note { margin-top: 20px; padding: 16px 19px; border: 1px solid #cbd4d3; border-radius: 8px; background: #e9efee; color: #2f4c56; font-size: 14px; line-height: 1.5; }
    </style>
    <main>
      <h1>The book has more than paragraphs</h1>
      <p>The reference has visual and structured information that can disappear when a PDF is flattened into plain text. The index keeps those parts as separate records.</p>
      <div class="columns">
        <section>
          <h2>Indexed material</h2>
          <ul>
            <li>48 pages of page-level text</li>
            <li>15 tables with named columns and complete rows</li>
            <li>18 searchable figure descriptions</li>
            <li>6 formula and worked-example records</li>
          </ul>
        </section>
        <section>
          <h2>At question time</h2>
          <ul>
            <li>Relevant chunks are ranked with TF-IDF cosine similarity</li>
            <li>Table and figure records retain their labels and PDF pages</li>
            <li>Supported arithmetic runs in Python</li>
            <li>Out-of-book questions return no sources</li>
          </ul>
        </section>
      </div>
      <div class="note">The figure descriptions were reviewed against the rendered PDF pages and saved locally. The app does not need a vision model to search them.</div>
    </main>
    """


def build_architecture_slide() -> str:
    return """
    <style>
      * { box-sizing: border-box; }
      body { margin: 0; background: #f4f2ed; color: #202a33; font-family: Inter, ui-sans-serif, system-ui, sans-serif; }
      .slide { min-height: 100vh; padding: 48px 64px; }
      h1 { max-width: 900px; margin: 0 0 14px; color: #1f3447; font: 500 42px/1.08 Georgia, serif; }
      .intro { max-width: 800px; margin: 0 0 28px; color: #4d5b67; font-size: 16px; line-height: 1.55; }
      .columns { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
      section { padding: 23px; border: 1px solid #d9ddd9; border-radius: 10px; background: #fffefa; }
      h2 { margin: 0 0 17px; color: #253b4e; font: 500 24px/1.2 Georgia, serif; }
      .steps { display: grid; gap: 8px; }
      .step { padding: 13px 15px; border: 1px solid #e1e4df; border-radius: 7px; background: #f7f6f2; font-size: 15px; line-height: 1.35; }
      .step.final { border-color: #becbd0; background: #edf2f4; color: #203d50; font-weight: 650; }
      .down { text-align: center; color: #687581; line-height: 1; }
      .validation { display: flex; align-items: center; justify-content: space-between; gap: 24px; margin-top: 18px; padding: 18px 21px; border: 1px solid #cbd4d3; border-radius: 9px; background: #e9efee; }
      .validation strong { display: block; color: #213f4f; font: 500 25px/1.2 Georgia, serif; }
      .validation span { display: block; margin-top: 5px; color: #4d5b67; font-size: 13px; }
      .checks { color: #344654; text-align: right; font-size: 13px; line-height: 1.6; }
      .foot { margin-top: 14px; color: #596672; font-size: 12px; line-height: 1.5; }
    </style>
    <main class="slide">
      <h1>From a 48-page PDF to a cited answer</h1>
      <p class="intro">The book is indexed once. Questions use the saved index, then return an answer with its physical PDF page and source label.</p>
      <div class="columns">
        <section>
          <h2>Preparing the book</h2>
          <div class="steps">
            <div class="step">Reference PDF · 48 pages</div>
            <div class="down">↓</div>
            <div class="step">PyMuPDF extracts page text</div>
            <div class="down">↓</div>
            <div class="step">15 tables · 18 figure descriptions · 6 formula records</div>
            <div class="down">↓</div>
            <div class="step final">133 chunks · TF-IDF vectors · local search index</div>
          </div>
        </section>
        <section>
          <h2>Answering a question</h2>
          <div class="steps">
            <div class="step">Question submitted to FastAPI /ask</div>
            <div class="down">↓</div>
            <div class="step">Retrieve matching chunks and check evidence coverage</div>
            <div class="down">↓</div>
            <div class="step">Python calculation handler or optional Gemini phrasing</div>
            <div class="down">↓</div>
            <div class="step final">Answer · page · type · table or figure label</div>
          </div>
        </section>
      </div>
      <div class="validation">
        <div><strong>25 of 25 evaluation questions passed</strong><span>Five questions in each required assessment category</span></div>
        <div class="checks">31 unit and API tests passed<br>48 pages indexed</div>
      </div>
      <p class="foot">This packaged walkthrough was recorded in local evidence mode. The applicant later smoke-tested the application with Gemini configured, but the 25-question benchmark was not rerun with Gemini. Retrieval uses TF-IDF, not a neural sentence-embedding model.</p>
    </main>
    """


def build_validation_slide() -> str:
    return """
    <style>
      * { box-sizing: border-box; }
      body { margin: 0; background: #f4f2ed; color: #202a33; font-family: Inter, ui-sans-serif, system-ui, sans-serif; }
      main { min-height: 100vh; padding: 56px 72px; }
      h1 { margin: 0 0 14px; color: #1f3447; font: 500 44px/1.08 Georgia, serif; }
      .lede { max-width: 820px; margin: 0 0 26px; color: #4d5b67; font-size: 16px; line-height: 1.55; }
      .results { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }
      article { padding: 22px; border: 1px solid #d9ddd9; border-radius: 9px; background: #fffefa; }
      strong { display: block; color: #213f4f; font: 500 34px/1.1 Georgia, serif; }
      article span { display: block; margin-top: 8px; color: #596672; font-size: 13px; }
      .note { margin-top: 22px; padding: 19px 21px; border: 1px solid #cbd4d3; border-radius: 9px; background: #e9efee; color: #344f59; font-size: 14px; line-height: 1.65; }
      .limits { margin-top: 20px; display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
      .limits section { padding: 17px 19px; border: 1px solid #d9ddd9; border-radius: 9px; background: #fffefa; }
      h2 { margin: 0 0 8px; color: #253b4e; font: 500 20px/1.2 Georgia, serif; }
      .limits p { margin: 0; color: #596672; font-size: 13px; line-height: 1.55; }
    </style>
    <main>
      <h1>What was checked</h1>
      <p class="lede">The project was rebuilt and tested after the code and interface review. These numbers come from the final local run.</p>
      <div class="results">
        <article><strong>25 / 25</strong><span>Assessment questions passed</span></article>
        <article><strong>31</strong><span>Automated unit and API tests passed</span></article>
        <article><strong>48 / 48</strong><span>Reference pages indexed</span></article>
      </div>
      <div class="note">The test questions cover text, tables, figures, calculations and questions outside the book. The report lists the expected answers, citations, development mistakes and remaining limits.</div>
      <div class="limits">
        <section><h2>What is included</h2><p>Python handlers for the selected calculations, a local TF-IDF index, source metadata, the FastAPI API and an optional Gemini adapter.</p></section>
        <section><h2>Remaining checks</h2><p>Gemini had a manual smoke test, but the full 25-question benchmark was not rerun with Gemini. Docker was configured but not run. TF-IDF is lexical retrieval, not neural sentence embeddings.</p></section>
      </div>
    </main>
    """


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    snapshots = load_live_snapshots()
    if snapshots["health"].get("indexed_chunks") != 133:
        raise RuntimeError("The API is not serving the latest 133-chunk index. Restart uvicorn after rebuilding.")

    with tempfile.TemporaryDirectory(prefix="nidus-demo-") as temp_name:
        temp = Path(temp_name)
        audio, durations = synthesize_audio(temp)
        frames_dir = temp / "frames"
        frames_dir.mkdir()
        frame_plan: list[tuple[Path, float]] = []
        html = (ROOT / "web" / "index.html").read_text(encoding="utf-8")
        css = (ROOT / "web" / "styles.css").read_text(encoding="utf-8")
        js = (ROOT / "web" / "app.js").read_text(encoding="utf-8")
        app_html = html.replace('<link rel="stylesheet" href="/static/styles.css">', f"<style>{css}</style>")

        init_script = """
        window.__NIDUS_DEMO = __DATA__;
        const nativeFetch = window.fetch.bind(window);
        window.fetch = async (input, init = {}) => {
          const url = String(input);
          const jsonResponse = (data, status = 200) => new Response(JSON.stringify(data), {
            status, headers: {"Content-Type":"application/json"}
          });
          if (url === "/health") return jsonResponse(window.__NIDUS_DEMO.health);
          if (url === "/ask") {
            const body = JSON.parse(init.body || "{}");
            const response = window.__NIDUS_DEMO.answers[body.question];
            return response ? jsonResponse(response) : jsonResponse({detail:"No captured API response."}, 404);
          }
          const match = url.match(/^\\/source\\/(table|figure)\\/(.+)$/);
          if (match) {
            const key = `${match[1]}/${decodeURIComponent(match[2])}`;
            const detail = window.__NIDUS_DEMO.sources[key];
            return detail ? jsonResponse(detail) : jsonResponse({detail:"Source not found."}, 404);
          }
          return nativeFetch(input, init);
        };
        """.replace("__DATA__", json.dumps(snapshots, ensure_ascii=False))
        app_html = app_html.replace('<script src="/static/app.js" defer></script>', f"<script>{init_script}</script><script>{js}</script>")

        def capture(page, name: str, seconds: float) -> None:
            image = frames_dir / f"{len(frame_plan):03d}_{name}.png"
            page.screenshot(path=str(image), full_page=False, animations="disabled")
            frame_plan.append((image, max(seconds, 0.1)))

        with sync_playwright() as playwright:
            print("Launching Chromium to render the real interface", flush=True)
            browser = playwright.chromium.launch(
                headless=True,
                executable_path="/usr/bin/chromium",
                args=["--no-sandbox"],
            )
            for segment_index, (key, _text) in enumerate(SEGMENTS):
                duration = durations[segment_index]
                print(f"Rendering demo section: {key} ({duration:.1f}s)", flush=True)
                page = browser.new_page(
                    viewport={"width": 1280, "height": 720},
                    device_scale_factor=1,
                )
                page.set_default_timeout(8000)

                if key == "design":
                    page.set_content(build_overview_slide(), wait_until="load")
                    capture(page, key, duration)
                elif key == "architecture":
                    page.set_content(build_architecture_slide(), wait_until="load")
                    capture(page, f"{key}_flow", duration * 0.58)
                    page.set_content(build_validation_slide(), wait_until="load")
                    capture(page, f"{key}_validation", duration * 0.42)
                else:
                    page.set_content(app_html, wait_until="load", timeout=15000)
                    page.locator('#status[data-state="ready"]').wait_for(timeout=5000)
                    if key == "intro":
                        print("Frontend ready:", page.locator("#status").inner_text(), flush=True)
                        capture(page, key, duration)
                    else:
                        question = QUESTIONS[key]
                        page.locator("#question").fill(question)
                        question_frame_duration = min(6.0, duration * 0.2)
                        capture(page, f"{key}_question", question_frame_duration)
                        page.locator("#ask-button").click()
                        page.locator(".answer-text").wait_for(timeout=10000)
                        if key in {"table", "figure"}:
                            page.locator(".detail").wait_for(timeout=10000)
                            page.locator(".detail").scroll_into_view_if_needed()
                        if key == "calculation":
                            if "$179,500" not in page.locator(".answer-text").inner_text():
                                raise RuntimeError("The recorded calculation did not return $179,500.")
                        if key == "figure" and "Reject" not in page.locator(".answer-text").inner_text():
                            raise RuntimeError("The recorded loan-tree answer was not Reject.")
                        if key == "abstain" and page.locator(".source-chip").count() != 0:
                            raise RuntimeError("The unsupported question unexpectedly returned a source.")
                        capture(page, key, duration - question_frame_duration)

                page.close()

            browser.close()

        clips_dir = temp / "clips"
        clips_dir.mkdir()
        clip_paths: list[Path] = []
        for index, (frame, seconds) in enumerate(frame_plan):
            clip = clips_dir / f"{index:03d}.mp4"
            subprocess.run([
                "ffmpeg", "-v", "error", "-y", "-loop", "1", "-framerate", "5",
                "-i", str(frame), "-t", f"{seconds:.6f}", "-vf", "format=yuv420p",
                "-r", "5", "-c:v", "libx264", "-preset", "medium", "-crf", "24",
                "-g", "150", "-an", str(clip),
            ], check=True)
            clip_paths.append(clip)

        concat_file = temp / "video_clips.txt"
        concat_file.write_text(
            "\n".join(f"file '{clip.as_posix()}'" for clip in clip_paths),
            encoding="utf-8",
        )
        silent_video = temp / "demo_silent.mp4"
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0",
            "-i", str(concat_file), "-c", "copy", str(silent_video),
        ], check=True)
        subprocess.run([
            "ffmpeg", "-v", "error", "-y", "-i", str(silent_video), "-i", str(audio),
            "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
            "-movflags", "+faststart", str(OUT),
        ], check=True)


    print(f"Created: {OUT}")
    print(f"Narration seconds: {sum(durations):.1f}")
    print(f"Visual frames: {len(frame_plan)}")
    print(f"Visual duration: {sum(seconds for _frame, seconds in frame_plan):.1f}s")
    print(f"Health: {snapshots['health']}")


if __name__ == "__main__":
    main()
