// Appends the selected customer's name to the printed title of the
// "Extrato" query reports, e.g. "Extrato de Cliente - Acme, Lda".
(() => {
	const REPORTS = [
		"Extrato de Cliente",
		"Extrato de Cliente Simplificado",
		"Extrato Geral de Facturas",
		"Relatorio Mensal de IVA",
	];
	const cache = {};

	function get_customer_name(customer) {
		if (!(customer in cache)) {
			// Synchronous so the print window opens in the same click
			// (browsers block window.open after an async round-trip).
			frappe.call({
				method: "frappe.client.get_value",
				args: { doctype: "Customer", filters: customer, fieldname: "customer_name" },
				async: false,
				callback: (r) => {
					cache[customer] = (r.message && r.message.customer_name) || customer;
				},
			});
		}
		return cache[customer] || customer;
	}

	$(document).on("app_ready", () => {
		const original = frappe.render_grid;
		if (!original || original.__extrato_patched) return;

		frappe.render_grid = function (opts) {
			const report = opts && opts.report;
			const cliente = opts && opts.filters && opts.filters.cliente;
			if (report && REPORTS.includes(report.report_name) && cliente && opts.title) {
				opts.title = `${opts.title} - ${get_customer_name(cliente)}`;
			}
			return original.apply(this, arguments);
		};
		frappe.render_grid.__extrato_patched = true;
	});
})();
