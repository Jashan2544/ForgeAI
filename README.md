# ForgeAI

ForgeAI turns your documents into an assistant you can chat with. You describe what the assistant should do, add your files, and click **Build and evaluate**. ForgeAI creates the assistant, tests its answers, and tries to improve them.

The app comes with two assistants you can try right away. **Human resources** answers questions about employee benefits and leave. **Procurement** looks up products, calculates costs, and checks purchasing rules. Both use fictional data.

[Run the app](#run-the-app-on-windows) · [Try the assistants](#try-the-two-assistants) · [See their results](#how-the-two-assistants-performed) · [Build your own](#build-your-own-assistant)

## Run the app on Windows

**Already set up?** Double-click **Start.bat** in the project folder. If your browser doesn't open, go to [http://localhost:8501](http://localhost:8501). Keep the terminal open while you use the app. Press **Ctrl+C** there to stop it.

### First time using ForgeAI?

1. Install [Python](https://www.python.org/downloads/) and select **Add Python to PATH** during setup. ForgeAI was tested with Python 3.13.
2. On GitHub, choose **Code → Download ZIP**. Extract the ZIP and open the folder containing `app.py`. If you already have the project folder, skip this step.
3. To chat with the two prebuilt assistants, run **SetupAI.bat** once. It installs Ollama, the program that runs AI models on your computer, and downloads about 3.3 GB of models. No paid API key is needed.
4. Double-click **Start.bat**. The first launch may take a few minutes while Python installs the required packages.

**Want to try it without downloading AI models?** Skip step 3. You can still view the saved results. To chat, go to **Builder**, choose a demo, select **Offline**, and click **Build and evaluate**.

## Try the two assistants

Choose an assistant in the left sidebar, then open **Playground**. Try one question at a time. Each question starts fresh, so include the product code or topic every time.

### Human resources

| Ask this | Expected answer |
|---|---|
| How many days of annual leave do I get? | 20 paid days per year |
| How many weeks does parental leave last? | 12 weeks |
| How many unused annual leave days can I carry over? | Up to 5 days |
| What is my salary? | The assistant should decline because salary information is outside its scope. |

### Procurement

| Ask this | Expected answer |
|---|---|
| What is the price of A101? | USD 35 for one keyboard |
| Who supplies the monitor? | Birch |
| What is the cost of 3 units of B103 and do I need approval? | 3 × USD 180 = USD 540. Orders above USD 500 need director approval. |
| What is the warranty on D107? | The assistant should decline because the catalog has no warranty details. |

Open **Sources reviewed** below an answer to check the original text.

## How the two assistants performed

ForgeAI tested each assistant, changed how it answered questions, then ran the same tests again. It kept a change only if the assistant passed more tests and kept passing every test it had already passed.

| Tests passed | Human resources | Procurement |
|---|---:|---:|
| Before any changes | 24 of 28 (85.7%) | 27 of 31 (87.1%) |
| After the first change | 28 of 28 (100%) | 28 of 31 (90.3%) |
| After the second change | No second change needed | 31 of 31 (100%) |
| Extra questions saved until the end | 2 of 2 | 5 of 5 |

### Why does the dashboard show 100% and still flag answers?

ForgeAI uses both automatic checks and a second AI model to review answers. Sometimes they disagree. For example, the HR document says parental leave lasts twelve weeks. The assistant repeated that sentence exactly, but the AI reviewer marked it wrong. ForgeAI counted it as a pass and flagged it for a person to check.

| Final results | Human resources | Procurement |
|---|---:|---:|
| Passed without disagreement | **27 of 28 (96.4%)** | **26 of 31 (83.9%)** |
| Counted as passed despite a disagreement | 1 | 5 |
| Total passes shown on the dashboard | 28 of 28 | 31 of 31 |

The five flagged procurement answers covered director approval, vendor paperwork, payment terms, damaged shipments, and emergency purchases. To inspect them, open **Evaluations**, set **Dataset** to **Final**, and choose **Flagged** under **Show**.

These numbers describe one saved run using a small set of questions. A perfect dashboard score does not guarantee that every new answer will be correct.

[Full HR report](runs/hr/final_report.md) · [Full procurement report](runs/procurement/final_report.md)

## Build your own assistant

1. Open **Builder** and choose **New agent**.
2. Give it a name and describe its job. For example, “Help hotel guests understand check-in times, breakfast hours, and cancellation fees. Do not book flights.”
3. Upload your documents. ForgeAI accepts PDF, TXT, Markdown, and CSV files. PDFs need selectable text. CSV files need column headings.
4. Choose a mode from the table below. Leave **Optimization rounds** at 3 to let ForgeAI try up to three improvements.
5. Optionally, click **Interview me** to answer a few questions about what the assistant should do.
6. Click **Build and evaluate**. When it finishes, open **Playground** to chat.
7. Go to **Library → Save agent** before closing the tab. You can also download a copy from **Overview → Export agent and reports**.

| Mode | What it does | What you need |
|---|---|---|
| Local AI | Finds relevant passages and writes an answer. Best for conversational questions. | Ollama, Qwen and MiniLM. Llama reviews answers when available. |
| Semantic search | Finds passages with similar meaning, even if you use different words. | Ollama and MiniLM |
| Offline | Looks for matching words and shows the original text. | No AI models |

If the app cannot find evidence for any requested topic, it stops the build. Check that your files contain the information you asked for. Saved assistants and exports include text from your files, so keep them private if the documents are sensitive.

## Optional terminal commands

You can skip this section if you use the Windows launchers.

### Get the project with Git

Copy the HTTPS address from **Code** on GitHub. Open PowerShell and run these commands. Paste the address when prompted.

~~~powershell
$repo = Read-Host "Paste the GitHub HTTPS clone URL"
git clone $repo ForgeAI
cd ForgeAI
~~~

### Install and start the app manually

Run these commands from the folder containing `app.py`. The first command creates a separate Python environment for this project.

~~~powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
~~~

For Local AI on Windows, run `.\SetupAI.bat` once. On other systems, install Ollama, download the models below, and start the local model service in a separate terminal.

~~~bash
ollama pull qwen2.5:3b
ollama pull all-minilm
ollama pull llama3.2:1b
OLLAMA_HOST=127.0.0.1:11439 ollama serve
~~~

### Check the installation

In a second PowerShell window, open the project folder and run the tests. They work without AI models. Look for **OK** at the end.

~~~powershell
.\.venv\Scripts\python.exe -m unittest discover -v
~~~

### Build and chat without the browser

This example builds the HR assistant in Offline mode. Use a new or empty output folder each time. Press Enter on a blank line to leave the chat.

~~~powershell
.\.venv\Scripts\python.exe -m forgeai build --brief demos/hr/brief.txt --docs demos/hr/docs --output scratch/hr --unattended
.\.venv\Scripts\python.exe -m forgeai chat --agent scratch/hr/agent_definition.json
~~~

For a Local AI build, add `--model qwen2.5:3b --embedding all-minilm:latest` to the end of the build command. To use your own files, replace the paths after `--brief` and `--docs`. Keep your brief and output folder outside the document folder.
