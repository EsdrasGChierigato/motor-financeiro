import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# Configuração da Página
st.set_page_config(page_title="Motor de Recuperação", layout="wide", page_icon="🛡️")

# Estilização Global Avançada (Cores e Cards)
st.markdown("""
    <style>
    .stApp { background-color: #0F1319; color: #E8ECF2; }
    
    .card-base { border-radius: 10px; padding: 20px; margin-bottom: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    .card-teal { background: linear-gradient(135deg, #1A362D 0%, #0F1319 100%); border-left: 5px solid #3FCFAD; }
    .card-red { background: linear-gradient(135deg, #3A1C1D 0%, #0F1319 100%); border-left: 5px solid #E1585C; }
    .card-blue { background: linear-gradient(135deg, #1C2B40 0%, #0F1319 100%); border-left: 5px solid #5B9DF5; }
    .card-amber { background: linear-gradient(135deg, #3D2D16 0%, #0F1319 100%); border-left: 5px solid #E8A33D; }
    .card-purple { background: linear-gradient(135deg, #2D1B36 0%, #0F1319 100%); border-left: 5px solid #9D5BCA; }
    
    .card-title { font-size: 14px; text-transform: uppercase; letter-spacing: 1px; color: #8A97AA; margin-bottom: 5px; }
    .card-value { font-size: 28px; font-weight: bold; font-family: monospace; }
    .val-teal { color: #3FCFAD; }
    .val-red { color: #E1585C; }
    .val-blue { color: #5B9DF5; }
    .val-amber { color: #E8A33D; }
    .val-purple { color: #9D5BCA; }

    .alert-box { background-color: rgba(225,88,92,0.15); border: 1px solid #E1585C; padding: 15px; border-radius: 8px; color: #FFF; font-weight: bold; border-left: 8px solid #E1585C;}
    .safe-box { background-color: rgba(63,207,173,0.15); border: 1px solid #3FCFAD; padding: 15px; border-radius: 8px; color: #FFF; font-weight: bold; border-left: 8px solid #3FCFAD;}
    
    .pago-text { color: #3FCFAD; text-decoration: line-through; opacity: 0.7; }
    .pendente-text { color: #E8ECF2; font-weight: bold; }
    .pendente-valor { color: #E8A33D; font-family: monospace; font-size: 16px;}
    .pago-valor { color: #3FCFAD; font-family: monospace; font-size: 16px; text-decoration: line-through; opacity: 0.7;}
    </style>
""", unsafe_allow_html=True)

# 1. Inicialização do Banco de Dados em Memória (Estado)
if 'income' not in st.session_state:
    st.session_state.income = {'Salário 1': 1940.89, 'Salário 2': 2100.00, 'Last Mile': 1400.00, 'Tickets (VA/VR)': 1860.00}
if 'fixed' not in st.session_state:
    st.session_state.fixed = {'Casa': 700.00, 'Carro (Parcela)': 1150.00, 'Carro (Seguro)': 193.00, 'Saúde': 680.00, 'Luz': 300.00, 'Água': 80.00, 'Internet': 100.00, 'DAS': 90.00, 'Academia': 100.00}
if 'variable' not in st.session_state:
    st.session_state.variable = {'Alimentação': 1860.00, 'Deslocamento Moto': 113.00, 'Lazer': 0.00}
if 'debts' not in st.session_state:
    st.session_state.debts = [
        {'id': 1, 'credor': 'Visa Infinite', 'saldo': 2359.46, 'parcela': 2359.46, 'default_ativo': True},
        {'id': 2, 'credor': 'Elo Nanquim', 'saldo': 2487.45, 'parcela': 2487.45, 'default_ativo': True},
        {'id': 3, 'credor': 'Renovação 1', 'saldo': 20484.04, 'parcela': 1257.28, 'default_ativo': True},
        {'id': 4, 'credor': 'Renovação 2', 'saldo': 3331.61, 'parcela': 171.08, 'default_ativo': True},
        {'id': 5, 'credor': 'Nubank', 'saldo': 500.00, 'parcela': 500.00, 'default_ativo': True}
    ]
if 'caixa_guerra' not in st.session_state:
    st.session_state.caixa_guerra = 1001.58

if 'pagos' not in st.session_state:
    st.session_state.pagos = {k: False for k in st.session_state.fixed.keys()}

# 2. Motor de Cálculo Analítico (Separação Rígida)
renda_fiduciaria = sum(v for k, v in st.session_state.income.items() if 'Tickets' not in k)
renda_restrita = st.session_state.income['Tickets (VA/VR)']

despesa_fixa = sum(st.session_state.fixed.values())
alimentacao = st.session_state.variable['Alimentação']

# Trava do Benefício
alim_via_beneficio = min(renda_restrita, alimentacao)
saldo_tickets = renda_restrita - alim_via_beneficio
alim_vazada_fiduciaria = alimentacao - alim_via_beneficio 

despesa_variavel_fiduciaria = sum(v for k, v in st.session_state.variable.items() if k != 'Alimentação') + alim_vazada_fiduciaria

divida_ativa = sum(d['parcela'] for d in st.session_state.debts if not d['default_ativo'])
divida_suspensa = sum(d['parcela'] for d in st.session_state.debts if d['default_ativo'])

saida_total_fiduciaria = despesa_fixa + despesa_variavel_fiduciaria + divida_ativa
resultado_livre = renda_fiduciaria - saida_total_fiduciaria

total_pago = sum(st.session_state.fixed[k] for k, status in st.session_state.pagos.items() if status)
total_pendente = despesa_fixa - total_pago
progresso_pagamento = total_pago / despesa_fixa if despesa_fixa > 0 else 0

# 3. Interface Principal
st.markdown("<h1 style='color: #E8ECF2;'>🛡️ Motor de Sobrevivência Financeira</h1>", unsafe_allow_html=True)

tabs = st.tabs(["📊 Painel Tático", "✅ Execução Mensal", "💳 Dívidas a Pagar", "🚫 Zona de Default", "💰 Caixa de Guerra", "⚙️ Ajustes"])

# --- ABA 1: PAINEL TÁTICO (SEPARAÇÃO VISUAL) ---
with tabs[0]:
    st.markdown("<h3 style='color: #3FCFAD;'>💵 DINHEIRO REAL (Conta Bancária)</h3>", unsafe_allow_html=True)
    st.write("Valores líquidos que impactam diretamente o seu poder de pagamento de contas.")
    
    col1, col2, col3 = st.columns(3)
    col1.markdown(f"""
    <div class="card-base card-teal">
        <div class="card-title">Entradas (Dinheiro)</div>
        <div class="card-value val-teal">R$ {renda_fiduciaria:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    col2.markdown(f"""
    <div class="card-base card-amber">
        <div class="card-title">Saídas (Contas + Dívidas Ativas)</div>
        <div class="card-value val-amber">R$ {saida_total_fiduciaria:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    cor_resultado = "val-teal" if resultado_livre >= 0 else "val-red"
    bg_resultado = "card-teal" if resultado_livre >= 0 else "card-red"
    col3.markdown(f"""
    <div class="card-base {bg_resultado}">
        <div class="card-title">Resultado Livre (Dinheiro)</div>
        <div class="card-value {cor_resultado}">R$ {resultado_livre:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    if resultado_livre < 0:
        st.markdown(f"<div class='alert-box'>⚠️ ALERTA CRÍTICO: Déficit real de R$ {abs(resultado_livre):.2f}. O dinheiro da conta não cobre o custo fixo e a dívida ativa atual.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='safe-box'>✔️ ESTÁVEL: Sobram R$ {resultado_livre:.2f} líquidos na conta.</div>", unsafe_allow_html=True)

    st.markdown("<br><h3 style='color: #9D5BCA;'>🍔 BENEFÍCIOS (Tickets VA/VR)</h3>", unsafe_allow_html=True)
    st.write("Capital restrito exclusivo para alimentação e supermercado.")
    
    cb1, cb2, cb3 = st.columns(3)
    cb1.markdown(f"""
    <div class="card-base card-purple">
        <div class="card-title">Saldo Tickets (VA/VR)</div>
        <div class="card-value val-purple">R$ {renda_restrita:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
    
    cb2.markdown(f"""
    <div class="card-base card-amber">
        <div class="card-title">Custo Alimentação</div>
        <div class="card-value val-amber">R$ {alimentacao:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    cor_ticket = "val-purple" if saldo_tickets >= 0 else "val-red"
    cb3.markdown(f"""
    <div class="card-base card-purple">
        <div class="card-title">Tickets Sobrantes</div>
        <div class="card-value {cor_ticket}">R$ {saldo_tickets:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
    
    if alim_vazada_fiduciaria > 0:
        st.markdown(f"<div class='alert-box'>⚠️ O custo com alimentação excedeu o Ticket em R$ {alim_vazada_fiduciaria:.2f}. Este valor será retirado do seu dinheiro real.</div>", unsafe_allow_html=True)

# --- ABA 2: EXECUÇÃO MENSAL (CHECKLIST) ---
with tabs[1]:
    st.markdown("### 📋 Bloco Intocável")
    c1, c2 = st.columns(2)
    c1.markdown(f"""<div class="card-base card-teal"><div class="card-title">Pago ✅</div><div class="card-value val-teal">R$ {total_pago:,.2f}</div></div>""", unsafe_allow_html=True)
    c2.markdown(f"""<div class="card-base card-amber"><div class="card-title">Pendente ⏳</div><div class="card-value val-amber">R$ {total_pendente:,.2f}</div></div>""", unsafe_allow_html=True)
    
    st.progress(progresso_pagamento)
    st.divider()

    for k, v in st.session_state.fixed.items():
        colA, colB, colC = st.columns([3, 2, 1])
        status = st.session_state.pagos[k]
        with colA:
            st.markdown(f"<span class='{'pago-text' if status else 'pendente-text'}'>{'✅' if status else '⏳'} {k}</span>", unsafe_allow_html=True)
        with colB:
            st.markdown(f"<span class='{'pago-valor' if status else 'pendente-valor'}'>R$ {v:,.2f}</span>", unsafe_allow_html=True)
        with colC:
            st.session_state.pagos[k] = st.checkbox("Pagar", value=status, key=f"chk_{k}")
        st.divider()

# --- ABA 3: DÍVIDAS E EMPRÉSTIMOS ---
with tabs[2]:
    st.markdown("### 💳 Painel de Empréstimos e Cartões")
    st.write("Esta secção lista a sua exposição aos bancos. Monitorize o que está a ser pago versus o que está suspenso estrategicamente.")
    
    d_ativas = [d for d in st.session_state.debts if not d['default_ativo']]
    d_suspensas = [d for d in st.session_state.debts if d['default_ativo']]
    
    st.markdown(f"<h4 style='color: #E1585C;'>🔴 A Pagar Este Mês (Ativas) - Total: R$ {sum(d['parcela'] for d in d_ativas):,.2f}</h4>", unsafe_allow_html=True)
    if not d_ativas:
        st.write("Nenhuma dívida está a consumir o fluxo de caixa fiduciário neste momento.")
    for d in d_ativas:
        st.markdown(f"**{d['credor']}**: Parcela de **R$ {d['parcela']:,.2f}** (Saldo Total: R$ {d['saldo']:,.2f})")
        
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"<h4 style='color: #8A97AA;'>⏸️ Suspensas (Em Default) - Total Bloqueado: R$ {sum(d['parcela'] for d in d_suspensas):,.2f}</h4>", unsafe_allow_html=True)
    if not d_suspensas:
        st.write("Nenhuma dívida encontra-se sob retenção de pagamento.")
    for d in d_suspensas:
        st.markdown(f"<span style='color: #8A97AA;'>**{d['credor']}**: Parcela de R$ {d['parcela']:,.2f} (Saldo Total: R$ {d['saldo']:,.2f})</span>", unsafe_allow_html=True)

# --- ABA 4: ZONA DE DEFAULT ---
with tabs[3]:
    st.markdown("### 🚫 Controlo de Inadimplência Estratégica")
    st.write("Desative a chave verde para suspender o pagamento de uma linha de crédito.")
    
    for i, d in enumerate(st.session_state.debts):
        colA, colB, colC = st.columns([3, 2, 1])
        with colA:
            st.markdown(f"<span style='color: {'#E1585C' if d['default_ativo'] else '#E8ECF2'}; font-weight: bold;'>{d['credor']}</span> <span style='color: #8A97AA; font-size: 12px;'>(Saldo: R$ {d['saldo']:,.2f})</span>", unsafe_allow_html=True)
        with colB:
            st.markdown(f"<span style='font-family: monospace; font-size: 16px;'>Parcela: R$ {d['parcela']:,.2f}</span>", unsafe_allow_html=True)
        with colC:
            st.session_state.debts[i]['default_ativo'] = not st.toggle("Pagar", value=not d['default_ativo'], key=f"tgl_{d['id']}")
        st.divider()

# --- ABA 5: CAIXA DE GUERRA ---
with tabs[4]:
    st.markdown("### 💰 Conta Neutra")
    st.markdown(f"""<div class="card-base card-blue" style="text-align: center;"><div class="card-title">Saldo Acumulado Blindado</div><div class="card-value val-blue" style="font-size: 40px;">R$ {st.session_state.caixa_guerra:,.2f}</div></div>""", unsafe_allow_html=True)
    if resultado_livre > 0:
        if st.button(f"🔒 ISOLAR R$ {resultado_livre:,.2f} NO CAIXA DE GUERRA", use_container_width=True):
            st.session_state.caixa_guerra += resultado_livre
            st.success("Operação executada!")

# --- ABA 6: AJUSTES (INPUTS) ---
with tabs[5]:
    st.markdown("### ⚙️ Calibragem do Sistema")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("<h4 style='color: #3FCFAD;'>Receitas</h4>", unsafe_allow_html=True)
        for k, v in st.session_state.income.items():
            st.session_state.income[k] = st.number_input(k, value=float(v), step=100.0)
    with col2:
        st.markdown("<h4 style='color: #E8A33D;'>Bloco Intocável</h4>", unsafe_allow_html=True)
        for k, v in st.session_state.fixed.items():
            st.session_state.fixed[k] = st.number_input(k, value=float(v), step=50.0)
            if k not in st.session_state.pagos: st.session_state.pagos[k] = False
    with col3:
        st.markdown("<h4 style='color: #8A97AA;'>Variáveis</h4>", unsafe_allow_html=True)
        for k, v in st.session_state.variable.items():
            st.session_state.variable[k] = st.number_input(k, value=float(v), step=50.0)