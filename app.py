import os

import gradio as gr
from dotenv import load_dotenv
from openai import APIError, OpenAI

from prompt import (
    efficiency_prompt, erp_prompt, maintenance_prompt,
    quality_prompt, router_prompt, system_prompt,
)

load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")
openrouter_key = os.getenv("OPENROUTER_API_KEY")
username = os.getenv("GRADIO_USERNAME")
password = os.getenv("GRADIO_PASSWORD")

if not api_key or not openrouter_key:
    raise ValueError(".env dosyasında iki sağlayıcının da API anahtarını tanımlayın.")
if not username or not password:
    raise ValueError("Gradio kullanıcı adı veya parolası eksik.")

client = OpenAI(api_key=api_key)
client_openrouter = OpenAI(
    base_url="https://openrouter.ai/api/v1", api_key=openrouter_key
)

prompts_list = {
    "maintenance": maintenance_prompt,
    "quality": quality_prompt,
    "efficiency": efficiency_prompt,
    "erp": erp_prompt,
    "general": "",
}


def router(message):
    try:
        response = client.chat.completions.create(
            model="gpt-4.1-mini",
            messages=[
                {"role": "system", "content": router_prompt},
                {"role": "user", "content": message},
            ],
        )
    except APIError:
        return ""

    if not response.choices:
        return ""
    category = (response.choices[0].message.content or "").strip().lower()
    return prompts_list.get(category, "")


def final_prompt(message):
    return system_prompt + "\n" + router(message)


def generate_response(message, history, model):
    if not message.strip():
        yield "Lütfen bir soru yazın."
        return

    if model == "OpenRouter":
        selected_client = client_openrouter
        model_id = "openai/gpt-4.1-mini"
    elif model == "OpenAI":
        selected_client = client
        model_id = "gpt-4.1-mini"
    else:
        yield "Lütfen bir sağlayıcı seçin."
        return

    messages = [{"role": "system", "content": final_prompt(message)}]
    for item in history:
        content = item["content"]
        # Gradio metni birden fazla blok halinde saklayabilir.
        if isinstance(content, list):
            content = "\n".join(block.get("text", "") for block in content)
        messages.append({"role": item["role"], "content": content})
    messages.append({"role": "user", "content": message})

    result = ""
    try:
        response = selected_client.chat.completions.create(
            model=model_id, messages=messages, stream=True
        )
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                result += chunk.choices[0].delta.content
                yield result
        if not result:
            yield "Boş yanıt geldi. Lütfen tekrar deneyin."
    except APIError:
        yield result + "\n\nYanıt tamamlanamadı. Bağlantınızı, API anahtarınızı ve kotanızı kontrol edin."


if __name__ == "__main__":
    provider = gr.Dropdown(
        choices=["OpenAI", "OpenRouter"], value="OpenAI", label="Yanıt sağlayıcısı"
    )
    demo = gr.ChatInterface(
        fn=generate_response,
        title="Industrial AI Assistant",
        description=(
            "Üretim, bakım, kalite ve ERP/MES sorularınızı sorun. "
            "Sınıflandırma için her soru OpenAI'a, sohbet geçmişi seçilen sağlayıcıya gider. "
            "Gizli şirket verilerini paylaşmayın."
        ),
        textbox=gr.Textbox(placeholder="Üretimde hangi sorunla karşılaştınız?", submit_btn=True),
        additional_inputs=[provider],
        additional_inputs_accordion=gr.Accordion("Sağlayıcı seçimi", open=True),
        examples=[
            ["Çevrim süresi 24 saniyeden 32 saniyeye çıktı. Üretim nasıl etkilenir?", "OpenAI"],
            ["Hatalı parça oranı %2'den %5'e çıktı. Önce hangi verileri incelemeliyim?", "OpenAI"],
            ["ERP ve MES arasında üretim emri nasıl aktarılır?", "OpenRouter"],
        ],
        cache_examples=False,
    )
    demo.launch(auth=(username, password), share=False)
