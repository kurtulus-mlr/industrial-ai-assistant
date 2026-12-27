# Industrial AI Assistant V1

A Turkish-language Gradio chatbot for manufacturing teams. It classifies each question, adds domain guidance to a shared system prompt, and streams a reply using the current conversation.

## Run locally on Windows

Install Python 3.12 and uv. In PowerShell, open the extracted project folder and run the following once.

```powershell
uv sync --locked
Copy-Item .env.example .env
```

Edit .env in VS Code. Enter an OpenAI key, an OpenRouter key and your own Gradio login credentials. All four values are required. Never commit this file. Start the app with the following command.

```powershell
uv run app.py
```

Open the local URL printed in the terminal and sign in. Stop the server with Ctrl+C.

## Try a conversation

1. Ask “Çevrim süremiz 24 saniyeden 32 saniyeye çıktı. Üretim nasıl etkilenir?”
2. Follow up with “Her çevrimde bir ürün çıkıyor. Sekiz saat kesintisiz çalışırsak kaç adet üretiriz?”
3. Check the expected counts of 1,200 and 900 units. Start a new chat to try another example.

## How it works

- app.py sends the latest message to OpenAI for classification into maintenance, quality, efficiency, ERP or general. Unknown categories and router API failures fall back to the base prompt.
- prompt.py holds the Turkish instructions and examples. Only the answer step receives prior messages.
- Both provider options use GPT-4.1 Mini. The dropdown selects the API endpoint. OpenRouter may forward requests to a downstream provider. Example questions include a preset provider.
- Each turn normally makes two billable API calls. Use synthetic data and keep confidential information out of the chat.
- The assistant has no live factory, ERP or MES access. Verify calculations and suggestions before acting. Follow site safety procedures.
