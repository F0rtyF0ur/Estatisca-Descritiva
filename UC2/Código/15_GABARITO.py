# ==============================================================================
# GABARITO COMENTADO — ATIVIDADE 1 (NÍVEL BÁSICO)
# ==============================================================================
print("=== GABARITO ATIVIDADE 1 ===")

# 1. Cria o DataFrame com os dados semanais de investimento e faturamento
df_marketing = pl.DataFrame({
    'Semana': [1, 2, 3, 4, 5, 6, 7, 8],
    'Investimento_Ads_Mil': [2.0, 3.5, 4.0, 5.5, 6.0, 7.5, 8.0, 10.0],
    'Faturamento_Mil': [18.0, 25.0, 29.0, 38.0, 40.0, 48.0, 52.0, 65.0]
})

# Calcula r e r² no Polars
res_mkt = df_marketing.select([ # Seleciona as colunas de interesse para o cálculo
    pl.corr('Investimento_Ads_Mil', 'Faturamento_Mil').alias('r_Pearson'), #    Calcula r de Pearson
    ((pl.corr('Investimento_Ads_Mil', 'Faturamento_Mil') ** 2) * 100).alias('r2_Explicado_pct') # Calcula r²%
])
print(res_mkt)
print()

# 2. Plota o gráfico de dispersão com reta de regressão
plt.figure(figsize=(7.5, 4))
sns.regplot(data=df_marketing.to_pandas(), x='Investimento_Ads_Mil', y='Faturamento_Mil', color='#08519c') # Plota o gráfico de dispersão com reta de regressão
plt.title('Investimento em Ads vs. Faturamento (r = +0.998 | r² = 99,6%)', fontweight='bold')
plt.xlabel('Investimento Semanal em Ads (R$ mil)')
plt.ylabel('Faturamento Semanal (R$ mil)')
plt.grid(True, linestyle='--', alpha=0.4) 
# Ajusta o espaçamento automático entre os gráficos e exibe na tela
#True → exibe a grade.
#linestyle='--' → usa linhas tracejadas.
#alpha=0.4 → deixa as linhas com 40% de opacidade (mais suaves).
plt.tight_layout()
plt.show()

# ==============================================================================
# GABARITO COMENTADO — ATIVIDADE 2 (NÍVEL INTERMEDIÁRIO)
# ==============================================================================
print("=== GABARITO ATIVIDADE 2 ===")

# 1, 2 e 3. Calcula r e r² agrupados por Estado em Março/2026 via scan_parquet()
correlacao_por_uf = (
    pl.scan_parquet('bolsa_familia_correlacao_3m.parquet')                   # Abre leitura preguiçosa no SSD
    .filter(pl.col('MES_COMPETENCIA') == '202603')                           # Filtra Março/2026
    .group_by('UF')                                                          # Agrupa por Estado
    .agg([
        pl.len().alias('Qtd_Registros'),                                     # Conta registros no estado
        pl.corr('QTD_DEPENDENTES', 'VALOR_PARCELA').alias('Correlacao_r'),   # Calcula r de Pearson
        ((pl.corr('QTD_DEPENDENTES', 'VALOR_PARCELA') ** 2) * 100).alias('Determinacao_r2_pct') # Calcula r²%
    ])
    .sort('Correlacao_r', descending=True)                                   # Ordena do maior r para o menor
    .collect()                                                               # Executa o plano otimizado
)

print(correlacao_por_uf)

# Extrai amostra de 1.500 registros do RJ para plotar o gráfico de dispersão sem travar a tela
amostra_rj = (
    pl.scan_parquet('bolsa_familia_correlacao_3m.parquet')
    .filter((pl.col('UF') == 'RJ') & (pl.col('MES_COMPETENCIA') == '202603'))
    .select(['QTD_DEPENDENTES', 'VALOR_PARCELA'])
    .collect()
    .sample(n=1500, seed=42)
    .to_pandas()
)

# Plota o gráfico de dispersão com linha de tendência
plt.figure(figsize=(8, 4.2))
sns.regplot(
    data=amostra_rj,
    x='QTD_DEPENDENTES',
    y='VALOR_PARCELA',
    scatter_kws={'alpha': 0.2, 'color': '#08519c'},
    line_kws={'color': '#de2d26', 'linewidth': 2}
)
plt.title('Dispersão RJ (Mar/2026): Qtd. de Dependentes vs. Valor da Parcela (r = +0.92)', fontweight='bold')
plt.xlabel('Quantidade de Dependentes na Família')
plt.ylabel('Valor da Parcela Recebida (R$)')
plt.grid(True, linestyle='--', alpha=0.4)
plt.tight_layout()
plt.show()