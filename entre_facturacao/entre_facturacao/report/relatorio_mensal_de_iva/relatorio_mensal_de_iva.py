"""Relatório Mensal de IVA: as facturas submetidas que têm IVA, uma linha por
factura com o cliente, valor líquido, IVA e total. Por omissão mostra o mês
anterior. Rascunhos, facturas canceladas e notas de crédito ficam de fora."""

import frappe
from frappe import _
from frappe.utils import flt, getdate

from entre_facturacao.entre_facturacao.report.extrato_geral_de_facturas.extrato_geral_de_facturas import (
	parse_lista,
)


def execute(filters=None):
	filters = filters or {}
	columns = get_columns()
	data = get_data(filters)
	report_summary = get_report_summary(data)
	if data:
		data.append(get_total_row(data))
	return columns, data, None, None, report_summary


def get_columns():
	return [
		{"label": _("Data"), "fieldname": "data", "fieldtype": "Date", "width": 95},
		{"label": _("Vencimento"), "fieldname": "vencimento", "fieldtype": "Date", "width": 95},
		{
			"label": _("Factura"),
			"fieldname": "factura",
			"fieldtype": "Link",
			"options": "Sales Invoice",
			"width": 120,
		},
		{
			"label": _("Cliente"),
			"fieldname": "cliente",
			"fieldtype": "Link",
			"options": "Customer",
			"width": 180,
		},
		{"label": _("Descrição"), "fieldname": "descricao", "fieldtype": "Data", "width": 220},
		{"label": _("Valor Líquido"), "fieldname": "valor_liquido", "fieldtype": "Currency", "width": 130},
		{"label": _("IVA"), "fieldname": "iva", "fieldtype": "Currency", "width": 120},
		{"label": _("Valor da Factura"), "fieldname": "valor_factura", "fieldtype": "Currency", "width": 130},
	]


def get_data(filters):
	conditions = ["si.docstatus = 1", "si.is_return = 0", "si.total_taxes_and_charges > 0"]
	params = {}
	series = parse_lista(filters.get("serie"))
	if series:
		conditions.append("si.naming_series IN %(series)s")
		params["series"] = tuple(series)
	if filters.get("empresa"):
		conditions.append("si.company = %(empresa)s")
		params["empresa"] = filters["empresa"]
	if filters.get("cliente"):
		conditions.append("si.customer = %(cliente)s")
		params["cliente"] = filters["cliente"]
	if filters.get("data_inicio"):
		conditions.append("si.posting_date >= %(data_inicio)s")
		params["data_inicio"] = filters["data_inicio"]
	if filters.get("data_fim"):
		conditions.append("si.posting_date <= %(data_fim)s")
		params["data_fim"] = filters["data_fim"]

	rows = frappe.db.sql(
		f"""
		SELECT si.name, si.posting_date, si.due_date, si.customer, si.invoice_title,
			si.net_total, si.total_taxes_and_charges, si.grand_total
		FROM `tabSales Invoice` si
		WHERE {" AND ".join(conditions)}
		ORDER BY si.posting_date DESC, si.name DESC
		""",
		params,
		as_dict=True,
	)

	return [
		{
			"data": getdate(r.posting_date),
			"vencimento": getdate(r.due_date) if r.due_date else None,
			"factura": r.name,
			"cliente": r.customer,
			"descricao": r.invoice_title or _("Factura Nº {0}").format(r.name),
			"valor_liquido": flt(r.net_total),
			"iva": flt(r.total_taxes_and_charges),
			"valor_factura": flt(r.grand_total),
		}
		for r in rows
	]


def get_total_row(linhas):
	total = {"descricao": _("Total"), "is_total_row": 1}
	for campo in ("valor_liquido", "iva", "valor_factura"):
		total[campo] = flt(sum(l[campo] for l in linhas))
	return total


def get_report_summary(linhas):
	if not linhas:
		return []
	return [
		{"value": len(linhas), "label": _("Facturas"), "datatype": "Int"},
		{"value": len({l["cliente"] for l in linhas}), "label": _("Clientes"), "datatype": "Int"},
		{
			"value": flt(sum(l["valor_factura"] for l in linhas)),
			"label": _("Total Facturado"),
			"datatype": "Currency",
		},
		{
			"value": flt(sum(l["iva"] for l in linhas)),
			"label": _("Total Imposto"),
			"datatype": "Currency",
			"indicator": "Blue",
		},
	]
