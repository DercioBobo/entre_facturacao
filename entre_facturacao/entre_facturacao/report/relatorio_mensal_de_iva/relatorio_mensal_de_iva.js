// Inside an IIFE: report scripts are evaluated in the global scope, and
// other reports already declare their own month helpers there.
(() => {
	const MESES = [
		"Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho",
		"Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro",
	];

	// Default period: the previous calendar month.
	const inicio_mes_anterior = frappe.datetime.add_months(frappe.datetime.month_start(), -1);
	const fim_mes_anterior = frappe.datetime.month_end(inicio_mes_anterior);
	const mes_anterior = MESES[parseInt(inicio_mes_anterior.substring(5, 7), 10) - 1];

	function apply_month() {
		const mes = frappe.query_report.get_filter_value("mes");
		if (!mes) return;
		const data_inicio_atual = frappe.query_report.get_filter_value("data_inicio");
		const ano = data_inicio_atual ? parseInt(data_inicio_atual.substring(0, 4), 10) : new Date().getFullYear();
		const month_index = MESES.indexOf(mes) + 1;
		const pad = (n) => String(n).padStart(2, "0");
		const last_day = new Date(ano, month_index, 0).getDate();
		frappe.query_report.set_filter_value({
			ano_fiscal: "",
			data_inicio: `${ano}-${pad(month_index)}-01`,
			data_fim: `${ano}-${pad(month_index)}-${pad(last_day)}`,
		});
	}

	frappe.query_reports["Relatorio Mensal de IVA"] = {
		filters: [
			{
				fieldname: "empresa",
				label: __("Empresa"),
				fieldtype: "Link",
				options: "Company",
				default: frappe.defaults.get_default("company"),
			},
			{
				fieldname: "cliente",
				label: __("Cliente"),
				fieldtype: "Link",
				options: "Customer",
			},
			{
				fieldname: "serie",
				label: __("Série"),
				fieldtype: "MultiSelectList",
				get_data: function (txt) {
					return frappe
						.call("entre_facturacao.entre_facturacao.report.extrato_geral_de_facturas.extrato_geral_de_facturas.get_series")
						.then((r) => {
							txt = (txt || "").toLowerCase();
							return (r.message || [])
								.filter((s) => s.toLowerCase().includes(txt))
								.map((s) => ({ value: s, description: "" }));
						});
				},
			},
			{
				fieldname: "mes",
				label: __("Mês"),
				fieldtype: "Select",
				options: "\n" + MESES.join("\n"),
				default: mes_anterior,
				on_change: apply_month,
			},
			{
				fieldname: "ano_fiscal",
				label: __("Ano Fiscal"),
				fieldtype: "Link",
				options: "Fiscal Year",
				on_change: () => {
					const fiscal_year = frappe.query_report.get_filter_value("ano_fiscal");
					if (!fiscal_year) return;
					frappe.db.get_value("Fiscal Year", fiscal_year, ["year_start_date", "year_end_date"]).then(({ message }) => {
						frappe.query_report.set_filter_value({
							mes: "",
							data_inicio: message.year_start_date,
							data_fim: message.year_end_date,
						});
					});
				},
			},
			{
				fieldname: "data_inicio",
				label: __("De"),
				fieldtype: "Date",
				default: inicio_mes_anterior,
			},
			{
				fieldname: "data_fim",
				label: __("Até"),
				fieldtype: "Date",
				default: fim_mes_anterior,
			},
		],

		formatter: (value, row, column, data, default_formatter) => {
			value = default_formatter(value, row, column, data);
			if (data && data.is_total_row) {
				return value ? `<b>${value}</b>` : value;
			}
			return value;
		},
	};
})();
