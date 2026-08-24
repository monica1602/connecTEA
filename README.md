# 🧩 ConnecTEA

> **Conectando pessoas autistas e suas famílias a profissionais e espaços verdadeiramente inclusivos.**

[![Deploy](https://img.shields.io/badge/deploy-Render-6C4EE0?style=flat-square&logo=render)](https://connectea.onrender.com)
[![Python](https://img.shields.io/badge/Python-3.10+-blue?style=flat-square&logo=python)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.0-black?style=flat-square&logo=flask)](https://flask.palletsprojects.com)
[![PWA](https://img.shields.io/badge/PWA-instalável-success?style=flat-square)](https://connectea.onrender.com)
[![License](https://img.shields.io/badge/licença-MIT-green?style=flat-square)](LICENSE)

---

## 🌐 Site oficial

**[https://connectea.onrender.com](https://connectea.onrender.com)**

> O ConnecTEA é um Progressive Web App (PWA) — pode ser instalado diretamente no celular como um aplicativo, sem precisar de loja de apps.

---

## 📌 Sobre o projeto

O ConnecTEA nasceu da necessidade real de famílias e pessoas com TEA (Transtorno do Espectro Autista) de encontrar espaços onde se sintam **seguros, respeitados e acolhidos**.

A plataforma conecta usuários a profissionais especializados e estabelecimentos preparados — desde clínicas e terapeutas até salões de beleza, restaurantes e espaços de lazer — utilizando a experiência da **própria comunidade TEA** como principal fonte de informação confiável.

---

## ✨ Funcionalidades principais

| Funcionalidade | Descrição |
|---|---|
| 👤 **Cadastro por perfil** | Pessoa com TEA, familiar, profissional, estabelecimento ou comunidade |
| 🧩 **Perfil sensorial** | Configure suas sensibilidades (auditiva, visual, tátil, olfativa, movimento) |
| 🔍 **Busca personalizada** | Filtre por ruído, iluminação, movimentação, especialidade e cidade |
| 📊 **Compatibilidade sensorial** | Score 0–100% calculado com base no seu perfil vs. o ambiente do local |
| ✅ **Selo TEA ConnecTEA** | Verificação de formação/capacitação em TEA com validação documental |
| 🌟 **Avaliações da comunidade** | Avaliações de pessoas com TEA e familiares têm destaque especial |
| 🔐 **Autenticidade garantida** | Cada avaliação recebe um hash SHA-256, garantindo integridade e imutabilidade |
| 📅 **Agendamentos** | Solicite agendamentos diretamente pela plataforma |
| 🚩 **Denúncias e moderação** | Reporte informações falsas ou avaliações inadequadas |
| 📱 **PWA instalável** | Funciona como app no celular (Android e iOS), com suporte offline |

---

## 🖼️ Capturas de tela

| Home | Busca com filtros | Perfil do profissional |
|:---:|:---:|:---:|
| ![Home](https://via.placeholder.com/260x520/6C4EE0/fff?text=Home) | ![Busca](https://via.placeholder.com/260x520/4E34C8/fff?text=Busca) | ![Perfil](https://via.placeholder.com/260x520/8B6FE8/fff?text=Perfil) |

---

## 🏗️ Arquitetura

```
connectea/
├── app.py               # Backend Flask — todas as rotas da API
├── models.py            # Modelos SQLAlchemy (SQLite local / PostgreSQL Render)
├── seed_data.py         # Dados iniciais para desenvolvimento
├── requirements.txt     # Dependências Python
├── Procfile             # Configuração de processo (Render/Heroku)
├── render.yaml          # Deploy automático no Render
└── static/
    ├── index.html       # SPA — Single Page Application
    ├── manifest.json    # PWA manifest
    ├── sw.js            # Service Worker (cache offline)
    ├── css/
    │   └── styles.css   # Design mobile-first
    ├── js/
    │   └── app.js       # Lógica frontend completa
    └── icons/
        ├── icon-192.png
        └── icon-512.png
```

### Stack

| Camada | Tecnologia |
|---|---|
| Backend | Python 3.10 + Flask 3.0 |
| Banco de dados | SQLite (dev) / PostgreSQL (produção) |
| ORM | SQLAlchemy 2 + Flask-SQLAlchemy |
| Autenticação | Flask-Login (sessão com cookie) |
| Frontend | HTML5 + CSS3 + JavaScript puro (sem frameworks) |
| Deploy | Render (free tier) |
| PWA | Web App Manifest + Service Worker |

---

## 🚀 Rodando localmente

### Pré-requisitos

- Python 3.10+
- pip

### Instalação

```bash
# 1. Clone o repositório
git clone https://github.com/monica1602/connecTEA.git
cd connecTEA

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Popule o banco com dados de exemplo
python seed_data.py

# 4. Inicie o servidor
python app.py
```

Acesse **http://localhost:5000**

### Contas de demonstração

| Conta | E-mail | Senha |
|---|---|---|
| 👩‍👦 Familiar (Mãe) | `maria@email.com` | `senha123` |
| 🙋 Pessoa com TEA | `joao@email.com` | `senha123` |
| 🩺 Profissional | `ana@email.com` | `senha123` |
| 🛡️ Administrador | `admin@connectea.com.br` | `admin123` |

---

## 📡 API — Principais endpoints

| Método | Rota | Descrição |
|---|---|---|
| `POST` | `/api/auth/register` | Cadastro de usuário |
| `POST` | `/api/auth/login` | Login |
| `GET` | `/api/search` | Busca com filtros sensoriais |
| `GET` | `/api/stats` | Estatísticas públicas |
| `GET` | `/api/profiles/:id` | Detalhes de um perfil |
| `POST` | `/api/profiles` | Criar perfil (prof./estabelecimento) |
| `GET/PUT` | `/api/user/sensory-profile` | Perfil sensorial do usuário |
| `GET/POST` | `/api/profiles/:id/reviews` | Listar / criar avaliações |
| `POST` | `/api/profiles/:id/appointments` | Solicitar agendamento |
| `POST` | `/api/reports` | Enviar denúncia |

### Parâmetros de busca (`GET /api/search`)

| Parâmetro | Tipo | Descrição |
|---|---|---|
| `q` | string | Busca por texto livre |
| `type` | `professional` \| `establishment` | Filtra por tipo |
| `specialty_id` | int | ID da especialidade |
| `city` | string | Cidade |
| `state` | string | Estado (UF) |
| `noise_max` | 1–5 | Nível máximo de ruído |
| `light_max` | 1–5 | Intensidade máxima de luz |
| `movement_max` | 1–5 | Movimentação máxima |
| `tea_verified` | `1` | Apenas com Selo TEA |

---

## 📋 Regras de negócio implementadas

<details>
<summary>Ver todas as 20 regras de negócio</summary>

| # | Regra | Implementação |
|---|---|---|
| RN01 | Cadastro de usuários por tipo | Model `User` com campo `role` |
| RN02 | Perfil sensorial | Model `SensoryProfile` com 5 dimensões (1–5) |
| RN03 | Busca personalizada por filtros sensoriais | `GET /api/search` com parâmetros `noise_max`, `light_max`, `movement_max` |
| RN04 | Informações sobre o ambiente | Campos `noise_level`, `light_level`, `movement_level`, `routine_notes`, `sensory_notes` no perfil |
| RN05 | Cadastro de profissionais e estabelecimentos | Model `Profile` com `profile_type` |
| RN06 | Verificação e Selo TEA | Campo `tea_verified` + rota `POST /api/profiles/:id/verify` (admin) |
| RN07 | Avaliações da comunidade | Model `Review` com rating 1–5 e dimensões sensoriais |
| RN08 | Prioridade para avaliações TEA/familiares | Ordenação por `reviewer_role` nas queries de reviews |
| RN09 | Autenticidade dos feedbacks | Hash SHA-256 gerado e armazenado em cada avaliação |
| RN10 | Histórico imutável de avaliações | Avaliações nunca deletadas, só alteração de `status` pela moderação |
| RN11 | Recomendação baseada no perfil | Método `compute_compatibility()` no model `Profile` |
| RN12 | Transparência das informações | Endpoint `GET /api/profiles/:id` retorna todos os dados |
| RN13 | Diferenciação profissionais/estabelecimentos | Campo `profile_type` + filtro `type` na busca |
| RN14 | Priorização de acessibilidade | Ordenação: verificados > compatibilidade > avaliação |
| RN15 | Validação antes do selo | Upload de documento + aprovação manual pelo admin |
| RN16 | Agendamentos | Model `Appointment` + rotas `POST/GET /api/appointments` |
| RN17 | Compatibilidade sensorial | Score 0–100% calculado por `Profile.compute_compatibility()` |
| RN18 | Atualização periódica das informações | Campo `last_info_update` atualizado automaticamente |
| RN19 | Denúncia de informações incorretas | Model `Report` + rota `POST /api/reports` |
| RN20 | Moderação | Painel admin + filtro de palavras + status `pending/approved/rejected/flagged` |

</details>

---

## 📱 Instalando como app no celular

### Android
1. Abra **[connectea.onrender.com](https://connectea.onrender.com)** no Chrome
2. Toque no menu (⋮) → **"Adicionar à tela inicial"**
3. Confirme — o ConnecTEA aparecerá como um app

### iPhone / iPad
1. Abra **[connectea.onrender.com](https://connectea.onrender.com)** no Safari
2. Toque em **Compartilhar** (ícone de caixa com seta)
3. Toque em **"Adicionar à Tela de Início"**
4. Confirme — o ConnecTEA aparecerá como um app

---

## 🗺️ Roadmap

- [ ] Mapa interativo com geolocalização
- [ ] Notificações push (Web Push API)
- [ ] Chat direto com profissional
- [ ] Avaliações com fotos
- [ ] Filtro por distância (km)
- [ ] Perfil com galeria de fotos do ambiente
- [ ] Integração com calendários (Google Calendar)
- [ ] Versão nativa Android/iOS (React Native)

---

## 🤝 Contribuindo

Contribuições são muito bem-vindas! Se você é pessoa com TEA, familiar, profissional ou simplesmente quer ajudar a construir uma plataforma mais inclusiva:

1. Faça um fork do repositório
2. Crie uma branch: `git checkout -b minha-contribuicao`
3. Commit suas mudanças: `git commit -m "Descrição clara da mudança"`
4. Push: `git push origin minha-contribuicao`
5. Abra um Pull Request

---

## 📄 Licença

Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.

---

## 💜 Sobre

O ConnecTEA foi desenvolvido com o objetivo de usar tecnologia como ferramenta de inclusão real. Cada funcionalidade foi pensada a partir das necessidades da comunidade autista — não apenas para ela, mas **com** ela.

> *"A acessibilidade não é um favor, é um direito."*

---

<div align="center">
  Feito com 💜 para a comunidade TEA
  <br/>
  <a href="https://connectea.onrender.com">connectea.onrender.com</a>
</div>
