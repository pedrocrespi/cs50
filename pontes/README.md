# PONTES — um diário gentil para quem vive fora

> **CS50 Final Project** · Flask + SQLite + Jinja2 + Chart.js + SVG
>
> Um lugar simples e acolhedor para você dizer “como foi meu dia?”, sem pressão.

PONTES nasceu de uma sensação real: quando a gente está longe de casa, tudo é novidade e, às vezes, um pouquinho de solidão aparece. O app convida você a fazer um **check‑in de 60 segundos** (humor, energia e uma frase curtinha), gera uma **mandala** que vira lembrança visual desse momento e ainda traz **frases PT‑EN** por contexto com botão ▶︎ **Ouvir**. Se quiser, dá pra enviar um cartão **“Estou bem”** para quem ama você — **sem expor nada privado**.

---

## 🌉 Por que este projeto existe

Porque tecnologia também pode cuidar da gente. PONTES é sobre criar **pequenas rotas de cuidado**: uma nota carinhosa, um gráfico simples que mostra que os dias oscilam (e está tudo bem), uma frase em inglês que salva no mercado, na academia, no ônibus. É um projeto **humano** — e, sim, **técnico** o bastante para brilhar no CS50.

---

## ✨ O que você faz aqui

* **Check‑in de 60s**: humor (1–5), energia (1–5), uma frase do dia e tags.
* **Mandala gerativa (SVG)**: arte única a cada entrada, baseada no seu texto e horário.
* **Dashboard**: sua linha do tempo + gráfico de humor/energia com **Chart.js**.
* **Frases PT‑EN**: por situação (gym, market, transit…), com **TTS** no navegador.
* **Compartilhar “Estou bem”**: link temporário com **token** para um cartão‑resumo.
* **Acessível e leve**: funciona localmente, sem depender de APIs externas.

---

## 🧭 Use em 1 minuto (local)

1. **Entre na pasta** do projeto:

   ```bash
   cd pontes
   ```
2. **(Opcional) Crie venv**:

   ```bash
   python -m venv .venv && source .venv/bin/activate
   ```
3. **Instale dependências**:

   ```bash
   pip install -r requirements.txt
   ```
4. **Rode o app** (o banco e as tabelas nascem automaticamente):

   ```bash
   python app.py
   # ou
   export FLASK_APP=app.py; export FLASK_DEBUG=1; flask run
   ```
5. Abra `http://127.0.0.1:5000/`, **crie sua conta**, faça 1–2 check‑ins e veja as mandalas 💫

### (Opcional) Popular frases PT‑EN

* Com `sqlite3`:

  ```bash
  sqlite3 pontes.db ".read seeds/seed_phrases.sql"
  sqlite3 pontes.db "SELECT situation, en, pt FROM phrases LIMIT 5;"
  ```
* Sem `sqlite3` (só Python):

  ```bash
  python - <<'PY'
  ```

import sqlite3
sql=open('seeds/seed_phrases.sql','r',encoding='utf-8').read()
con=sqlite3.connect('pontes.db'); con.executescript(sql); con.commit(); con.close()
print('Seed ok!')
PY

```

---

## 🗂️ Estrutura do projeto
```

pontes/
app.py
requirements.txt
/static/
styles.css
/templates/
base.html
login.html
register.html
checkin.html
dashboard.html
entry.html
phrases.html
share_safe.html
/seeds/
seed_phrases.sql
pontes.db   # criado em runtime

```

---

## 🧩 Rotas principais
- **Auth**: `/register`, `/login`, `/logout`
- **Core**: `/checkin` (GET/POST), `/dashboard`, `/entry/<id>`
- **Mandala**: `/mandala/<entry_id>.svg` (gerada on‑the‑fly)
- **Frases**: `/phrases` (lista/filtra por `?sit=`)
- **Compartilhar**: `POST /share/create` e `GET /share/safe/<token>`

---

## 🔎 Como funciona por baixo do capô
- **Flask + Jinja2** para rotas e templates.
- **SQLite (CS50 SQL)** para persistência local simples.
- **Chart.js** para o gráfico de humor/energia.
- **Web Speech API** para falar as frases em inglês (sem instalar nada).
- **SVG** puro para as mandalas: leve, acessível e bonito.

### 🎨 Mandala gerativa (resumo gostoso)
- Puxa uma **semente** do seu texto + tags + horário (`SHA‑256`).
- Transforma em parâmetros visuais: **pétalas (8–15)**, **raio**, **jitter**.
- As **cores** vêm de Humor (HUE) e Energia (Saturação) em **HSL**.
- Desenha círculos/polígonos em **simetria radial** — resultado: uma lembrança visual do seu momento.

---

## 🔐 Privacidade, sem nó na cabeça
- Senhas com hash (`werkzeug.security`).
- Sessões com **Flask‑Session** (filesystem).
- Consultas parametrizadas (CS50 SQL).
- Link “Estou bem” usa **token aleatório** com expiração e mostra **apenas** um cartão‑resumo (nada de notas detalhadas).
- Lembrete amigo: este app é educativo; não substitui apoio médico/psicológico.

---

## ♿ Acessibilidade
- Contraste alto, tipografia legível e navegação por teclado.
- SVG com `aria-label`. Textos curtos e claros.

---

## ✅ Checklist de teste (5 passos)
1) Criar conta e efetuar **2–3 check‑ins**.
2) Ver a **mandala** no item e no detalhe.
3) Conferir o **gráfico** no dashboard.
4) Abrir **/phrases**, escolher situação e clicar ▶︎ **Ouvir**.
5) Gerar link **“Estou bem”**, abrir em aba anônima e checar o cartão.

### Se algo não aparecer
- **Frases dão erro?** Garanta que a tabela `phrases` existe e rode o seed.
- **Gráfico vazio?** Faça pelo menos 2 entradas; carregue o Chart.js antes do script.
- **/checkin em branco?** Verifique se `checkin.html` existe e o bloco `{% block content %}` está dentro do `<main>` de `base.html`.

---

## 🛣️ Roadmap (carinhoso, pós‑MVP)
- Exportar **CSV** dos seus check‑ins.
- **i18n** total (PT/EN com comutador).
- Mini **sentiment** offline (palavras‑chave).
- “**Perfis olfativos**”: vincular notas de perfume a memórias marcantes.

---


**Autor:** Pedro · **Ideia & código:** feito com carinho para quem está construindo pontes longe de casa.


