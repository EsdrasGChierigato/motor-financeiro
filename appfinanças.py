import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px

st.set_page_config(page_title="Motor de Recuperação", layout="wide", page_icon="🛡️")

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

# 1. Estado Inicial
if 'income' not in st.session_state:
    st.session_state.income = {'Salário DAEV': 1940.89, 'Salário TJSP': 2100.00, 'Last Mile': 1400.00, 'Tickets (VA/VR) Mensal': 1860.00}
if 'fixed' not in st.session_state:
    st.session_state.fixed = {'Casa': 700.00, 'Carro (Parcela)': 1150.00, 'Carro (Seguro)': 193.00, 'Saúde': 680.00, 'Luz': 300.00, 'Água': 80.00, 'Internet': 100.00, 'DAS': 90.00, 'Academia': 100.00}
if 'variable' not in st.session_state:
    st.session_state.variable = {'Deslocamento Moto': 113.00, 'Lazer': 0.00}
if 'debts' not in st.session_state:
    st.session_state.debts = [
        {'id': 1, 'credor': 'Visa Infinite', 'saldo': 2359.46, 'parcela': 2359.46, 'default_ativo': True},
        {'id': 2, 'credor': 'Elo Nanquim', 'saldo': 2487.45, 'parcela': 2487.45, 'default_ativo': True},
        {'id': 3, 'credor': 'BB Renovação 1 (34x)', 'saldo': 42747.52, 'parcela': 1257.28, 'default_ativo': True},
        {'id': 4, 'credor': 'BB Renovação 2 (60x)', 'saldo': 10264.80, 'parcela': 171.08, 'default_ativo': True},
        {'id': 5, 'credor': 'BB Crédito Salário (10x)', 'saldo': 1382.70, 'parcela': 138.27, 'default_ativo': True},
        {'id': 6, 'credor': 'Nubank (Fatura/Parc)', 'saldo': 536.80, 'parcela': 536.80, 'default_ativo': True}
    ]
if 'gastos_ticket' not in st.session_state:
    # Histórico extraído dos seus comprovativos
    st.session_state.gastos_ticket = [
        {'local': 'EMPORIO REDEPAS', 'valor': 81.73},
        {'local': 'SUPERMERCADINHO JOTAPE', 'valor': 60.36},
        {'local': 'FRATELLI', 'valor': 54.50}
    ]
if 'caixa_guerra' not in st.session_state:
    st.session_state.caixa_guerra = 1001.58
if 'pagos' not in st.session_state:
    st.session_state.pagos = {k: False for k in st.session_state.fixed.keys()}

# 2. Motor Analítico
renda_fiduciaria = sum(v for k, v in st.session_state.income.items() if 'Tickets' not in k)
renda_restrita = st.session_state.income['Tickets (VA/VR) Mensal']
despesa_fixa = sum(st.session_state.fixed.values())

# Alimentação agora é calculada dinamicamente com base nos lançamentos da nova aba
alimentacao = sum(g['valor'] for g in st.session_state.gastos_ticket)

alim_via_beneficio = min(renda_restrita, alimentacao)
saldo_tickets = renda_restrita - alim_via_beneficio
alim_vazada_fiduciaria = alimentacao - alim_via_beneficio 

despesa_variavel_fiduciaria = sum(v for k, v in st.session_state.variable.items()) + alim_vazada_fiduciaria

divida_ativa = sum(d['parcela'] for d in st.session_state.debts if not d['default_ativo'])
divida_suspensa = sum(d['parcela'] for d in st.session_state.debts if d['default_ativo'])

saida_total_fiduciaria = despesa_fixa + despesa_variavel_fiduciaria + divida_ativa
resultado_livre = renda_fiduciaria - saida_total_fiduciaria

total_pago = sum(st.session_state.fixed[k] for k, status in st.session_state.pagos.items() if status)
total_pendente = despesa_fixa - total_pago
progresso_pagamento = total_pago / despesa_fixa if despesa_fixa > 0 else 0

# 3. Interface Visual
st.markdown("<h1 style='color: #E8ECF2;'>🛡️ Motor de Sobrevivência Financeira</h1>", unsafe_allow_html=True)
tabs = st.tabs(["📊 Painel Tático", "🎟️ Gestão VA/VR", "✅ Execução", "💳 Dívidas", "🚫 Zona Default", "💰 Reserva", "⚙️ Ajustes"])

# --- ABA 1: PAINEL TÁTICO ---
with tabs[0]:
    st.markdown("<h3 style='color: #3FCFAD;'>💵 DINHEIRO REAL (Liquidez Fiduciária)</h3>", unsafe_allow_html=True)
    c1, c2, c3 = st.columns(3)
    c1.markdown(f"""<div class="card-base card-teal"><div class="card-title">Entradas</div><div class="card-value val-teal">R$ {renda_fiduciaria:,.2f}</div></div>""", unsafe_allow_html=True)
    c2.markdown(f"""<div class="card-base card-amber"><div class="card-title">Saídas Operacionais</div><div class="card-value val-amber">R$ {saida_total_fiduciaria:,.2f}</div></div>""", unsafe_allow_html=True)
    cor_res, bg_res = ("val-teal", "card-teal") if resultado_livre >= 0 else ("val-red", "card-red")
    c3.markdown(f"""<div class="card-base {bg_res}"><div class="card-title">Resultado Livre</div><div class="card-value {cor_res}">R$ {resultado_livre:,.2f}</div></div>""", unsafe_allow_html=True)

    if resultado_livre < 0:
        st.markdown(f"<div class='alert-box'>⚠️ ALERTA: Déficit de R$ {abs(resultado_livre):.2f}. Ative o Default em mais passivos.</div>", unsafe_allow_html=True)
    else:
        st.markdown(f"<div class='safe-box'>✔️ ESTÁVEL: Sobram R$ {resultado_livre:.2f} líquidos. Proteja-os.</div>", unsafe_allow_html=True)

    if alim_vazada_fiduciaria > 0:
        st.markdown(f"<br><div class='alert-box'>⚠️ SOBRECARGA ALIMENTAR: Os seus gastos excederam o limite do Ticket em R$ {alim_vazada_fiduciaria:.2f}. Este rombo está a ser pago com o seu dinheiro do banco.</div>", unsafe_allow_html=True)

# --- ABA 2: GESTÃO VA/VR (NOVA ABA DE TICKETS) ---
with tabs[1]:
    st.markdown("<h3 style='color: #9D5BCA;'>🍔 Livro-Razão Alimentar (Tickets)</h3>", unsafe_allow_html=True)
    cb1, cb2, cb3 = st.columns(3)
    cb1.markdown(f"""<div class="card-base card-purple"><div class="card-title">Orçamento Ticket</div><div class="card-value val-purple">R$ {renda_restrita:,.2f}</div></div>""", unsafe_allow_html=True)
    cb2.markdown(f"""<div class="card-base card-amber"><div class="card-title">Total Consumido</div><div class="card-value val-amber">R$ {alimentacao:,.2f}</div></div>""", unsafe_allow_html=True)
    cor_tk = "val-purple" if saldo_tickets >= 0 else "val-red"
    cb3.markdown(f"""<div class="card-base card-purple"><div class="card-title">Saldo Restante</div><div class="card-value {cor_tk}">R$ {saldo_tickets:,.2f}</div></div>""", unsafe_allow_html=True)
    
    st.markdown("#### 📝 Lançar Nova Despesa")
    colA, colB, colC = st.columns([2, 1, 1])
    with colA:
        novo_local = st.text_input("Local da Compra (Ex: Mercado X)", key="input_local")
    with colB:
        novo_valor = st.number_input("Valor Gasto (R$)", min_value=0.0, step=10.0, key="input_valor")
    with colC:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("Adicionar Despesa", use_container_width=True):
            if novo_local and novo_valor > 0:
                st.session_state.gastos_ticket.append({'local': novo_local, 'valor': novo_valor})
                st.rerun()

    st.markdown("#### 🛒 Histórico de Compras")
    for i, gasto in enumerate(st.session_state.gastos_ticket):
        c_local, c_val, c_del = st.columns([3, 1, 1])
        c_local.markdown(f"**{gasto['local']}**")
        c_val.markdown(f"<span style='font-family: monospace; color: #E8A33D;'>R$ {gasto['valor']:,.2f}</span>", unsafe_allow_html=True)
        if c_del.button("❌", key=f"del_{i}"):
            st.session_state.gastos_ticket.pop(i)
            st.rerun()
        st.divider()

# --- ABA 3: EXECUÇÃO ---
with tabs[2]:
    st.markdown("### 📋 Bloco Intocável (Pagamentos)")
    c1, c2 = st.columns(2)
    c1.markdown(f"""<div class="card-base card-teal"><div class="card-title">Pago ✅</div><div class="card-value val-teal">R$ {total_pago:,.2f}</div></div>""", unsafe_allow_html=True)
    c2.markdown(f"""<div class="card-base card-amber"><div class="card-title">Pendente ⏳</div><div class="card-value val-amber">R$ {total_pendente:,.2f}</div></div>""", unsafe_allow_html=True)
    st.progress(progresso_pagamento)
    for k, v in st.session_state.fixed.items():
        ca, cb, cc = st.columns([3, 2, 1])
        status = st.session_state.pagos[k]
        with ca: st.markdown(f"<span class='{'pago-text' if status else 'pendente-text'}'>{'✅' if status else '⏳'} {k}</span>", unsafe_allow_html=True)
        with cb: st.markdown(f"<span class='{'pago-valor' if status else 'pendente-valor'}'>R$ {v:,.2f}</span>", unsafe_allow_html=True)
        with cc: st.session_state.pagos[k] = st.checkbox("Pagar", value=status, key=f"chk_{k}")
        st.divider()

# --- ABA 4: DÍVIDAS ---
with tabs[3]:
    st.markdown("### 💳 Monitorização do Passivo (Dívidas)")
    d_ativas = [d for d in st.session_state.debts if not d['default_ativo']]
    d_suspensas = [d for d in st.session_state.debts if d['default_ativo']]
    st.markdown(f"<h4 style='color: #E1585C;'>🔴 A Pagar Este Mês - R$ {sum(d['parcela'] for d in d_ativas):,.2f}</h4>", unsafe_allow_html=True)
    for d in d_ativas: st.markdown(f"**{d['credor']}**: Parcela **R$ {d['parcela']:,.2f}** (Saldo Total: R$ {d['saldo']:,.2f})")
    st.markdown(f"<br><h4 style='color: #8A97AA;'>⏸️ Em Default Estratégico - Bloqueado: R$ {sum(d['parcela'] for d in d_suspensas):,.2f}</h4>", unsafe_allow_html=True)
    for d in d_suspensas: st.markdown(f"<span style='color: #8A97AA;'>**{d['credor']}**: Parcela R$ {d['parcela']:,.2f} (Total Estimado: R$ {d['saldo']:,.2f})</span>", unsafe_allow_html=True)

# --- ABA 5: ZONA DEFAULT ---
with tabs[4]:
    st.markdown("### 🚫 Chaves de Inadimplência")
    for i, d in enumerate(st.session_state.debts):
        ca, cb, cc = st.columns([3, 2, 1])
        with ca: st.markdown(f"<span style='color: {'#E1585C' if d['default_ativo'] else '#E8ECF2'}; font-weight: bold;'>{d['credor']}</span>", unsafe_allow_html=True)
        with cb: st.markdown(f"<span style='font-family: monospace;'>R$ {d['parcela']:,.2f}/mês</span>", unsafe_allow_html=True)
        with cc: st.session_state.debts[i]['default_ativo'] = not st.toggle("Pagar", value=not d['default_ativo'], key=f"tgl_d_{i}")
        st.divider()

# --- ABA 6: RESERVA ---
with tabs[5]:
    st.markdown("### 💰 Reserva Tática (Caixa de Guerra)")
    st.markdown(f"""<div class="card-base card-blue" style="text-align: center;"><div class="card-title">Saldo Blindado</div><div class="card-value val-blue" style="font-size: 40px;">R$ {st.session_state.caixa_guerra:,.2f}</div></div>""", unsafe_allow_html=True)
    if resultado_livre > 0:
        if st.button(f"🔒 ISOLAR R$ {resultado_livre:,.2f} DE EXCEDENTE", use_container_width=True):
            st.session_state.caixa_guerra += resultado_livre
            st.success("Excedente transferido para o caixa de guerra!")

# --- ABA 7: AJUSTES ---
with tabs[6]:
    st.markdown("### ⚙️ Ajustes Manuais")
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown("<h5 style='color: #3FCFAD;'>Receitas Fixas</h5>", unsafe_allow_html=True)
        for k, v in st.session_state.income.items(): st.session_state.income[k] = st.number_input(k, value=float(v), step=100.0)
    with c2:
        st.markdown("<h5 style='color: #E8A33D;'>Despesas Fixas</h5>", unsafe_allow_html=True)
        for k, v in st.session_state.fixed.items(): st.session_state.fixed[k] = st.number_input(k, value=float(v), step=50.0)
        if k not in st.session_state.pagos: st.session_state.pagos[k] = False
    with c3:
        st.markdown("<h5 style='color: #8A97AA;'>Variáveis Fiduciárias</h5>", unsafe_allow_html=True)
        for k, v in st.session_state.variable.items(): st.session_state.variable[k] = st.number_input(k, value=float(v), step=50.0)