import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

# Configuração da Página
st.set_page_config(page_title="Motor de Recuperação", layout="wide", page_icon="🛡️")

# Estilização Global
st.markdown("""
    <style>
    .metric-container { background-color: #1E2530; border-radius: 8px; padding: 15px; border: 1px solid #2A3241; }
    .alert-box { background-color: rgba(225,88,92,0.1); border: 1px solid #E1585C; padding: 10px; border-radius: 5px; color: #E8ECF2; }
    .safe-box { background-color: rgba(63,207,173,0.1); border: 1px solid #3FCFAD; padding: 10px; border-radius: 5px; color: #E8ECF2; }
    .pago-text { color: #8A97AA; text-decoration: line-through; }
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

# Cálculos do Checklist de Pagamentos
total_pago = sum(st.session_state.fixed[k] for k, status in st.session_state.pagos.items() if status)
total_pendente = despesa_fixa - total_pago
progresso_pagamento = total_pago / despesa_fixa if despesa_fixa > 0 else 0

# 3. Interface Principal
st.title("🛡️ Motor de Sobrevivência Financeira")

tabs = st.tabs(["Diagnóstico (Inputs)", "Painel Tático", "Execução Mensal ✅", "Zona de Default", "Caixa de Guerra"])

# --- ABA 1: DIAGNÓSTICO ---
with tabs[0]:
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("Receitas")
        for k, v in st.session_state.income.items():
            st.session_state.income[k] = st.number_input(k, value=float(v), step=100.0)
            
    with col2:
        st.subheader("Bloco Intocável (Fixas)")
        for k, v in st.session_state.fixed.items():
            st.session_state.fixed[k] = st.number_input(k, value=float(v), step=50.0)
            # Sincroniza o dicionário de pagamentos caso uma nova conta seja adicionada
            if k not in st.session_state.pagos:
                st.session_state.pagos[k] = False
            
    with col3:
        st.subheader("Variáveis")
        for k, v in st.session_state.variable.items():
            st.session_state.variable[k] = st.number_input(k, value=float(v), step=50.0)

# --- ABA 2: PAINEL TÁTICO ---
with tabs[1]:
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Liquidez Entrante (R$)", f"R$ {renda_fiduciaria:,.2f}")
    c2.metric("Custo da Operação (R$)", f"R$ {saida_total_fiduciaria:,.2f}")
    c3.metric("Resultado do Mês", f"R$ {resultado_livre:,.2f}", delta=resultado_livre)
    c4.metric("Dívida Suspensa (Default)", f"R$ {divida_suspensa:,.2f}", delta_color="inverse")

    if resultado_livre < 0:
        st.markdown(f"<div class='alert-box'><b>ALERTA CRÍTICO:</b> Déficit de R$ {abs(resultado_livre):.2f}. O sistema vai colapsar. Ative o Default em mais passivos ou corte variáveis.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='safe-box'><b>OPERAÇÃO ESTÁVEL:</b> Margem de R$ {resultado_livre:.2f} garantida. Proteja esse capital na conta neutra.</div>", unsafe_allow_html=True)

    # Gráfico de Alocação
    labels = ['Moradia/Utilidades', 'Logística (Carro)', 'Saúde/Física', 'Dívidas Ativas', 'Variáveis']
    moradia = st.session_state.fixed['Casa'] + st.session_state.fixed['Luz'] + st.session_state.fixed['Água'] + st.session_state.fixed['Internet']
    logistica = st.session_state.fixed['Carro (Parcela)'] + st.session_state.fixed['Carro (Seguro)']
    saude = st.session_state.fixed['Saúde'] + st.session_state.fixed['Academia']
    
    fig = px.pie(values=[moradia, logistica, saude, divida_ativa, despesa_variavel_fiduciaria], names=labels, hole=0.4, color_discrete_sequence=['#5B9DF5', '#E8A33D', '#3FCFAD', '#E1585C', '#8A97AA'])
    fig.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='#E8ECF2')
    st.plotly_chart(fig, use_container_width=True)

# --- ABA 3: EXECUÇÃO MENSAL (CHECKLIST) ---
with tabs[2]:
    st.markdown("### 📋 Controle de Obrigações (Bloco Intocável)")
    st.write("Acompanhe o escoamento do seu capital fiduciário ao longo do mês.")
    
    c1, c2 = st.columns(2)
    c1.metric("Total Pago", f"R$ {total_pago:,.2f}")
    c2.metric("Pendente de Pagamento", f"R$ {total_pendente:,.2f}")
    
    st.progress(progresso_pagamento, text=f"Progresso de Quitação: {progresso_pagamento*100:.1f}%")
    st.divider()

    for k, v in st.session_state.fixed.items():
        colA, colB, colC = st.columns([3, 1, 1])
        status = st.session_state.pagos[k]
        
        with colA:
            if status:
                st.markdown(f"<span class='pago-text'>**{k}**</span>", unsafe_allow_html=True)
            else:
                st.write(f"**{k}**")
        with colB:
            if status:
                st.markdown(f"<span class='pago-text'>R$ {v:,.2f}</span>", unsafe_allow_html=True)
            else:
                st.write(f"R$ {v:,.2f}")
        with colC:
            st.session_state.pagos[k] = st.checkbox("✅ Pago", value=status, key=f"chk_{k}")
        st.divider()

# --- ABA 4: ZONA DE DEFAULT ---
with tabs[3]:
    st.markdown("### Controle de Inadimplência Estratégica")
    st.write("Desative a chave verde para suspender o pagamento de uma linha de crédito e proteger o fluxo de caixa.")
    
    for i, d in enumerate(st.session_state.debts):
        colA, colB, colC = st.columns([3, 1, 1])
        with colA:
            st.write(f"**{d['credor']}** (Saldo: R$ {d['saldo']:,.2f})")
        with colB:
            st.write(f"Parcela: R$ {d['parcela']:,.2f}")
        with colC:
            novo_status = not st.toggle("Pagar", value=not d['default_ativo'], key=f"tgl_{d['id']}")
            st.session_state.debts[i]['default_ativo'] = novo_status
        st.divider()

# --- ABA 5: CAIXA DE GUERRA ---
with tabs[4]:
    st.markdown("### 🛡️ Conta Neutra (Reserva Tática)")
    st.metric("Saldo Acumulado Blindado", f"R$ {st.session_state.caixa_guerra:,.2f}")
    
    st.write("Transfira o saldo positivo do mês para acelerar a formação do caixa de guerra para futura quitação de dívidas com deságio.")
    
    if resultado_livre > 0:
        if st.button(f"Isolar R$ {resultado_livre:,.2f} no Caixa de Guerra"):
            st.session_state.caixa_guerra += resultado_livre
            st.success(f"Operação executada! Caixa de Guerra atualizado para R$ {st.session_state.caixa_guerra:,.2f}")