import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# Configuração da Página
st.set_page_config(page_title="Motor de Recuperação", layout="wide", page_icon="🛡️")

# Estilização Global Avançada (Cores e Cards)
st.markdown("""
    <style>
    /* Fundo geral e fontes */
    .stApp { background-color: #0F1319; color: #E8ECF2; }
    
    /* Cards Customizados */
    .card-base { border-radius: 10px; padding: 20px; margin-bottom: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.3); }
    .card-teal { background: linear-gradient(135deg, #1A362D 0%, #0F1319 100%); border-left: 5px solid #3FCFAD; }
    .card-red { background: linear-gradient(135deg, #3A1C1D 0%, #0F1319 100%); border-left: 5px solid #E1585C; }
    .card-blue { background: linear-gradient(135deg, #1C2B40 0%, #0F1319 100%); border-left: 5px solid #5B9DF5; }
    .card-amber { background: linear-gradient(135deg, #3D2D16 0%, #0F1319 100%); border-left: 5px solid #E8A33D; }
    
    /* Textos dentro dos cards */
    .card-title { font-size: 14px; text-transform: uppercase; letter-spacing: 1px; color: #8A97AA; margin-bottom: 5px; }
    .card-value { font-size: 28px; font-weight: bold; font-family: monospace; }
    .val-teal { color: #3FCFAD; }
    .val-red { color: #E1585C; }
    .val-blue { color: #5B9DF5; }
    .val-amber { color: #E8A33D; }

    /* Alertas e Status */
    .alert-box { background-color: rgba(225,88,92,0.15); border: 1px solid #E1585C; padding: 15px; border-radius: 8px; color: #FFF; font-weight: bold; border-left: 8px solid #E1585C;}
    .safe-box { background-color: rgba(63,207,173,0.15); border: 1px solid #3FCFAD; padding: 15px; border-radius: 8px; color: #FFF; font-weight: bold; border-left: 8px solid #3FCFAD;}
    
    /* Checklist Visual */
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

# Novo Estado: Controle de Pagamentos
if 'pagos' not in st.session_state:
    st.session_state.pagos = {k: False for k in st.session_state.fixed.keys()}

# 2. Motor de Cálculo Analítico
renda_fiduciaria = sum(v for k, v in st.session_state.income.items() if 'Tickets' not in k)
renda_restrita = st.session_state.income['Tickets (VA/VR)']

despesa_fixa = sum(st.session_state.fixed.values())
alimentacao = st.session_state.variable['Alimentação']

# Trava do VA/VR
alim_via_beneficio = min(renda_restrita, alimentacao)
alim_vazada = alimentacao - alim_via_beneficio

despesa_variavel_fiduciaria = sum(v for k, v in st.session_state.variable.items() if k != 'Alimentação') + alim_vazada

divida_ativa = sum(d['parcela'] for d in st.session_state.debts if not d['default_ativo'])
divida_suspensa = sum(d['parcela'] for d in st.session_state.debts if d['default_ativo'])

saida_total_fiduciaria = despesa_fixa + despesa_variavel_fiduciaria + divida_ativa
resultado_livre = renda_fiduciaria - saida_total_fiduciaria

total_pago = sum(st.session_state.fixed[k] for k, status in st.session_state.pagos.items() if status)
total_pendente = despesa_fixa - total_pago
progresso_pagamento = total_pago / despesa_fixa if despesa_fixa > 0 else 0

# 3. Interface Principal
st.markdown("<h1 style='color: #E8ECF2;'>🛡️ Motor de Sobrevivência Financeira</h1>", unsafe_allow_html=True)

tabs = st.tabs(["📊 Painel Tático", "✅ Execução Mensal", "🚫 Zona de Default", "💰 Caixa de Guerra", "⚙️ Ajustes (Inputs)"])

# --- ABA 1: PAINEL TÁTICO (VISUAL) ---
with tabs[0]:
    st.markdown("### Visão Geral do Sistema")
    
    # Cards HTML Customizados
    col1, col2, col3, col4 = st.columns(4)
    
    col1.markdown(f"""
    <div class="card-base card-teal">
        <div class="card-title">Liquidez Entrante</div>
        <div class="card-value val-teal">R$ {renda_fiduciaria:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    col2.markdown(f"""
    <div class="card-base card-amber">
        <div class="card-title">Custo da Operação</div>
        <div class="card-value val-amber">R$ {saida_total_fiduciaria:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    cor_resultado = "val-teal" if resultado_livre >= 0 else "val-red"
    bg_resultado = "card-teal" if resultado_livre >= 0 else "card-red"
    col3.markdown(f"""
    <div class="card-base {bg_resultado}">
        <div class="card-title">Resultado do Mês</div>
        <div class="card-value {cor_resultado}">R$ {resultado_livre:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    col4.markdown(f"""
    <div class="card-base card-blue">
        <div class="card-title">Dívida Suspensa</div>
        <div class="card-value val-blue">R$ {divida_suspensa:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)

    # Alertas
    st.markdown("<br>", unsafe_allow_html=True)
    if resultado_livre < 0:
        st.markdown(f"<div class='alert-box'>⚠️ ALERTA CRÍTICO: Déficit de R$ {abs(resultado_livre):.2f}. O sistema vai colapsar. Ative o Default em mais passivos ou corte variáveis.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='safe-box'>✔️ OPERAÇÃO ESTÁVEL: Margem de R$ {resultado_livre:.2f} garantida. Proteja esse capital na conta neutra.</div>", unsafe_allow_html=True)

    # Gráfico de Alocação
    st.markdown("<br>### Distribuição do Custo", unsafe_allow_html=True)
    labels = ['Moradia/Utilidades', 'Logística (Carro)', 'Saúde/Física', 'Dívidas Ativas', 'Variáveis']
    moradia = st.session_state.fixed['Casa'] + st.session_state.fixed['Luz'] + st.session_state.fixed['Água'] + st.session_state.fixed['Internet']
    logistica = st.session_state.fixed['Carro (Parcela)'] + st.session_state.fixed['Carro (Seguro)']
    saude = st.session_state.fixed['Saúde'] + st.session_state.fixed['Academia']
    
    fig = px.pie(values=[moradia, logistica, saude, divida_ativa, despesa_variavel_fiduciaria], names=labels, hole=0.5, 
                 color_discrete_sequence=['#5B9DF5', '#E8A33D', '#3FCFAD', '#E1585C', '#8A97AA'])
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#E8ECF2', showlegend=True)
    st.plotly_chart(fig, use_container_width=True)

# --- ABA 2: EXECUÇÃO MENSAL (CHECKLIST VISUAL) ---
with tabs[1]:
    st.markdown("### 📋 Controle de Obrigações (Bloco Intocável)")
    
    c1, c2 = st.columns(2)
    c1.markdown(f"""
    <div class="card-base card-teal">
        <div class="card-title">Total Pago ✅</div>
        <div class="card-value val-teal">R$ {total_pago:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
    c2.markdown(f"""
    <div class="card-base card-amber">
        <div class="card-title">Pendente de Pagamento ⏳</div>
        <div class="card-value val-amber">R$ {total_pendente:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.progress(progresso_pagamento, text=f"Progresso de Quitação: {progresso_pagamento*100:.1f}%")
    st.divider()

    for k, v in st.session_state.fixed.items():
        colA, colB, colC = st.columns([3, 2, 1])
        status = st.session_state.pagos[k]
        
        with colA:
            if status:
                st.markdown(f"<span class='pago-text'>✅ {k}</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"<span class='pendente-text'>⏳ {k}</span>", unsafe_allow_html=True)
        with colB:
            if status:
                st.markdown(f"<span class='pago-valor'>R$ {v:,.2f}</span>", unsafe_allow_html=True)
            else:
                st.markdown(f"<span class='pendente-valor'>R$ {v:,.2f}</span>", unsafe_allow_html=True)
        with colC:
            st.session_state.pagos[k] = st.checkbox("Pagar", value=status, key=f"chk_{k}")
        st.divider()

# --- ABA 3: ZONA DE DEFAULT ---
with tabs[2]:
    st.markdown("### 🚫 Controle de Inadimplência Estratégica")
    st.markdown("<p style='color: #8A97AA;'>Desative a chave verde para suspender o pagamento de uma linha de crédito e proteger o fluxo de caixa.</p>", unsafe_allow_html=True)
    
    for i, d in enumerate(st.session_state.debts):
        colA, colB, colC = st.columns([3, 2, 1])
        with colA:
            cor_credor = "#E1585C" if d['default_ativo'] else "#E8ECF2"
            st.markdown(f"<span style='color: {cor_credor}; font-weight: bold;'>{d['credor']}</span> <span style='color: #8A97AA; font-size: 12px;'>(Saldo: R$ {d['saldo']:,.2f})</span>", unsafe_allow_html=True)
        with colB:
            st.markdown(f"<span style='font-family: monospace; font-size: 16px;'>Parcela: R$ {d['parcela']:,.2f}</span>", unsafe_allow_html=True)
        with colC:
            novo_status = not st.toggle("Pagar", value=not d['default_ativo'], key=f"tgl_{d['id']}")
            st.session_state.debts[i]['default_ativo'] = novo_status
        st.divider()

# --- ABA 4: CAIXA DE GUERRA ---
with tabs[3]:
    st.markdown("### 💰 Conta Neutra (Reserva Tática)")
    st.markdown(f"""
    <div class="card-base card-blue" style="text-align: center;">
        <div class="card-title">Saldo Acumulado Blindado</div>
        <div class="card-value val-blue" style="font-size: 40px;">R$ {st.session_state.caixa_guerra:,.2f}</div>
    </div>
    """, unsafe_allow_html=True)
    
    if resultado_livre > 0:
        st.markdown(f"<br><div style='text-align: center; color: #8A97AA;'>Você tem <b>R$ {resultado_livre:,.2f}</b> livres este mês. Transfira para a conta neutra para blindar esse valor.</div><br>", unsafe_allow_html=True)
        _, btn_col, _ = st.columns([1, 2, 1])
        with btn_col:
            if st.button(f"🔒 ISOLAR R$ {resultado_livre:,.2f} NO CAIXA DE GUERRA", use_container_width=True):
                st.session_state.caixa_guerra += resultado_livre
                st.success(f"Operação executada! Caixa de Guerra atualizado.")
    else:
        st.markdown("<br><div style='text-align: center; color: #E1585C;'>Não há liquidez excedente este mês para blindar.</div>", unsafe_allow_html=True)

# --- ABA 5: AJUSTES (INPUTS) ---
with tabs[4]:
    st.markdown("### ⚙️ Calibragem do Sistema")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("<h4 style='color: #3FCFAD;'>Receitas</h4>", unsafe_allow_html=True)
        for k, v in st.session_state.income.items():
            st.session_state.income[k] = st.number_input(k, value=float(v), step=100.0)
            
    with col2:
        st.markdown("<h4 style='color: #E8A33D;'>Bloco Intocável (Fixas)</h4>", unsafe_allow_html=True)
        for k, v in st.session_state.fixed.items():
            st.session_state.fixed[k] = st.number_input(k, value=float(v), step=50.0)
            if k not in st.session_state.pagos:
                st.session_state.pagos[k] = False
            
    with col3:
        st.markdown("<h4 style='color: #8A97AA;'>Variáveis</h4>", unsafe_allow_html=True)
        for k, v in st.session_state.variable.items():
            st.session_state.variable[k] = st.number_input(k, value=float(v), step=50.0)