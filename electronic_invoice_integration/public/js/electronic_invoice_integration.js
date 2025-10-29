/**
 * Electronic Invoice Integration - Main JavaScript
 * Handles the UI interactions and API calls for the invoice matching interface
 */

frappe.provide("electronic_invoice_integration");

electronic_invoice_integration.InvoicePreview = class {
	constructor(wrapper) {
		this.wrapper = wrapper;
		this.setup_interface();
	}

	setup_interface() {
		// Initialize the two-column preview interface
		this.create_layout();
		this.bind_events();
	}

	create_layout() {
		const html = `
			<div class="invoice-preview-layout">
				<div class="preview-header">
					<div class="invoice-meta">
						<span class="invoice-number"></span>
						<span class="status-tag"></span>
					</div>
					<div class="action-buttons">
						<button class="btn btn-primary" id="match-and-import">Match & Import</button>
						<button class="btn btn-secondary" id="save-draft">Save as Draft</button>
						<button class="btn btn-danger" id="reject-invoice">Reject</button>
					</div>
				</div>
				
				<div class="preview-content">
					<div class="left-column">
						<div class="incoming-invoice-section">
							<h3>Incoming Electronic Invoice</h3>
							<div class="invoice-details">
								<div class="vendor-info">
									<label>Vendor:</label>
									<span class="vendor-name"></span>
									<span class="vendor-vat"></span>
								</div>
								<div class="invoice-info">
									<label>Total Amount:</label>
									<span class="total-amount"></span>
									<label>Currency:</label>
									<span class="currency"></span>
								</div>
							</div>
							
							<div class="items-table">
								<table class="table table-striped">
									<thead>
										<tr>
											<th>Description</th>
											<th>Qty</th>
											<th>Unit Price</th>
											<th>Total</th>
										</tr>
									</thead>
									<tbody class="items-list"></tbody>
								</table>
							</div>
						</div>
					</div>
					
					<div class="right-column">
						<div class="matching-section">
							<h3>ERPNext Matching</h3>
							
							<div class="vendor-matching">
								<h4>Vendor Matching</h4>
								<div class="matching-field" id="vendor-matching-field">
									<!-- Vendor matching component will be inserted here -->
								</div>
							</div>
							
							<div class="item-matching">
								<h4>Item Matching</h4>
								<div class="items-matching-list">
									<!-- Item matching components will be inserted here -->
								</div>
							</div>
							
							<div class="processing-options">
								<h4>Processing Options</h4>
								<div class="form-group">
									<label>
										<input type="checkbox" id="auto-create-items"> Auto-create new items
									</label>
								</div>
								<div class="form-group">
									<label>
										<input type="checkbox" id="auto-create-prices"> Auto-create prices
									</label>
								</div>
								<div class="form-group">
									<label>
										<input type="checkbox" id="require-approval"> Require manual approval
									</label>
								</div>
							</div>
						</div>
					</div>
				</div>
			</div>
		`;
		
		this.wrapper.html(html);
	}

	bind_events() {
		const me = this;
		
		// Match & Import button
		me.wrapper.on('click', '#match-and-import', function() {
			me.process_match_and_import();
		});
		
		// Save as Draft button
		me.wrapper.on('click', '#save-draft', function() {
			me.save_as_draft();
		});
		
		// Reject button
		me.wrapper.on('click', '#reject-invoice', function() {
			me.reject_invoice();
		});
	}

	load_invoice_data(invoice_name) {
		const me = this;
		
		frappe.call({
			method: "electronic_invoice_integration.api.get_invoice_data",
			args: {
				invoice_name: invoice_name
			},
			callback: function(r) {
				if (r.message) {
					me.populate_invoice_interface(r.message);
				}
			}
		});
	}

	populate_invoice_interface(data) {
		const me = this;
		
		// Populate header information
		me.wrapper.find('.invoice-number').text(data.invoice_number);
		me.wrapper.find('.vendor-name').text(data.vendor_name);
		me.wrapper.find('.vendor-vat').text(data.vendor_vat_id || '');
		me.wrapper.find('.total-amount').text(data.total_amount);
		me.wrapper.find('.currency').text(data.currency);
		me.wrapper.find('.status-tag').text(data.status).addClass('status-' + data.status.toLowerCase());
		
		// Populate items
		const itemsHtml = data.items.map(item => `
			<tr data-item-index="${item.idx}">
				<td>${item.item_description}</td>
				<td>${item.quantity}</td>
				<td>${item.unit_price}</td>
				<td>${item.total_amount}</td>
			</tr>
		`).join('');
		
		me.wrapper.find('.items-list').html(itemsHtml);
		
		// Initialize matching components
		me.setup_vendor_matching(data.vendor_match_status, data.matched_supplier);
		me.setup_item_matching(data.items);
	}

	setup_vendor_matching(match_status, matched_supplier) {
		const me = this;
		const container = me.wrapper.find('#vendor-matching-field');
		
		let html = '';
		
		if (match_status === 'Matched' && matched_supplier) {
			html = `
				<div class="match-result matched">
					<i class="fa fa-check-circle text-success"></i>
					<span>Supplier matched: ${matched_supplier}</span>
					<button class="btn btn-sm btn-outline-primary change-match">Change</button>
				</div>
			`;
		} else if (match_status === 'Not Matched') {
			html = `
				<div class="match-status not-matched">
					<div class="alert alert-warning">
						<i class="fa fa-exclamation-triangle"></i>
						Supplier not found
					</div>
					<button class="btn btn-primary create-supplier">Create New Supplier</button>
					<input type="text" class="form-control supplier-search" placeholder="Search existing suppliers...">
					<div class="supplier-suggestions"></div>
				</div>
			`;
		}
		
		container.html(html);
		
		// Bind supplier matching events
		container.find('.create-supplier').on('click', () => {
			me.create_new_supplier();
		});
		
		container.find('.supplier-search').on('input', function() {
			me.search_suppliers($(this).val(), container.find('.supplier-suggestions'));
		});
	}

	setup_item_matching(items) {
		const me = this;
		const container = me.wrapper.find('.items-matching-list');
		
		let html = '';
		
		items.forEach((item, index) => {
			html += `
				<div class="item-matching-field" data-item-index="${index}">
					<div class="item-description">
						<strong>${item.item_description}</strong>
						<span class="text-muted">Qty: ${item.quantity}, Price: ${item.unit_price}</span>
					</div>
					<div class="matching-controls">
						${me.create_item_matching_component(item, index)}
					</div>
				</div>
			`;
		});
		
		container.html(html);
	}

	create_item_matching_component(item, index) {
		if (item.matched_item) {
			return `
				<div class="match-result matched">
					<i class="fa fa-check-circle text-success"></i>
					<span>Item matched: ${item.matched_item}</span>
					<button class="btn btn-sm btn-outline-primary change-item-match" data-item-index="${index}">Change</button>
					<div class="match-confidence">Confidence: ${item.match_confidence || 0}%</div>
				</div>
			`;
		} else {
			return `
				<div class="match-status not-matched">
					<div class="form-group">
						<input type="text" class="form-control item-search" placeholder="Search items..." data-item-index="${index}">
						<div class="item-suggestions"></div>
					</div>
					<div class="create-item-options">
						<label>
							<input type="checkbox" class="create-new-item" data-item-index="${index}"> Create new item
						</label>
						<div class="item-creation-form" style="display: none;">
							<input type="text" class="form-control new-item-name" placeholder="Item Name" data-item-index="${index}">
							<select class="form-control new-item-group" data-item-index="${index}">
								<option value="">Select Item Group</option>
							</select>
							<input type="number" class="form-control new-item-price" placeholder="Selling Price" step="0.01" data-item-index="${index}">
						</div>
					</div>
				</div>
			`;
		}
	}

	search_suppliers(query, suggestions_container) {
		if (query.length < 2) {
			suggestions_container.empty();
			return;
		}

		frappe.call({
			method: "electronic_invoice_integration.api.search_suppliers",
			args: {
				query: query
			},
			callback: function(r) {
				if (r.message) {
					const html = r.message.map(supplier => `
						<div class="suggestion-item" data-supplier="${supplier.name}">
							${supplier.supplier_name}
							<small class="text-muted">(${supplier.name})</small>
						</div>
					`).join('');
					suggestions_container.html(html);
				}
			}
		});
	}

	search_items(query, suggestions_container, item_index) {
		if (query.length < 2) {
			suggestions_container.empty();
			return;
		}

		frappe.call({
			method: "electronic_invoice_integration.api.search_items",
			args: {
				query: query
			},
			callback: function(r) {
				if (r.message) {
					const html = r.message.map(item => `
						<div class="suggestion-item" data-item="${item.name}" data-item-index="${item_index}">
							${item.item_name}
							<small class="text-muted">(${item.item_code})</small>
						</div>
					`).join('');
					suggestions_container.html(html);
				}
			}
		});
	}

	process_match_and_import() {
		const me = this;
		
		// Show loading state
		me.show_loading('Processing invoice...');
		
		frappe.call({
			method: "electronic_invoice_integration.api.process_invoice_import",
			args: {
				invoice_name: me.current_invoice_name,
				auto_create_items: me.wrapper.find('#auto-create-items').is(':checked'),
				auto_create_prices: me.wrapper.find('#auto-create-prices').is(':checked'),
				require_approval: me.wrapper.find('#require-approval').is(':checked')
			},
			callback: function(r) {
				me.hide_loading();
				if (r.message && r.message.success) {
					frappe.msgprint('Invoice processed successfully!');
					me.close_preview();
				} else {
					frappe.msgprint('Error processing invoice: ' + (r.message.error || 'Unknown error'));
				}
			}
		});
	}

	show_loading(message) {
		this.wrapper.find('.preview-layout').append(`
			<div class="loading-overlay">
				<div class="loading-message">${message}</div>
				<div class="spinner"></div>
			</div>
		`);
	}

	hide_loading() {
		this.wrapper.find('.loading-overlay').remove();
	}

	close_preview() {
		// Close the preview interface
		this.wrapper.empty();
		if (cur_dialog) {
			cur_dialog.hide();
		}
	}
};

// Initialize invoice preview when page loads
frappe.pages['invoice-preview'].on_page_load = function(wrapper) {
	new electronic_invoice_integration.InvoicePreview(wrapper);
};

// Bulk actions for invoice list
frappe.provide("electronic_invoice_integration.bulk_actions");

electronic_invoice_integration.bulk_actions.init = function() {
	// Add bulk action buttons to electronic invoice list
	frappe.listview.settings['Electronic Invoice'].bulk_actions = [
		{
			label: 'Match Invoices',
			action: function(items) {
				bulk_match_invoices(items.map(item => item.name));
			}
		},
		{
			label: 'Create Purchase Invoices',
			action: function(items) {
				bulk_create_purchase_invoices(items.map(item => item.name));
			}
		},
		{
			label: 'Export Data',
			action: function(items) {
				export_invoice_data(items.map(item => item.name));
			}
		}
	];
};

function bulk_match_invoices(invoice_names) {
	frappe.call({
		method: "electronic_invoice_integration.tasks.bulk_process_invoices",
		args: {
			invoice_names: invoice_names,
			action: "match"
		},
		callback: function(r) {
			if (r.message) {
				frappe.msgprint(`Bulk matching completed: ${r.message.summary.success} successful, ${r.message.summary.errors} errors`);
				frappe.set_route('List', 'Electronic Invoice');
			}
		}
	});
}

function bulk_create_purchase_invoices(invoice_names) {
	frappe.call({
		method: "electronic_invoice_integration.tasks.bulk_process_invoices",
		args: {
			invoice_names: invoice_names,
			action: "create_purchase_invoices"
		},
		callback: function(r) {
			if (r.message) {
				frappe.msgprint(`Bulk processing completed: ${r.message.summary.success} successful, ${r.message.summary.errors} errors`);
				frappe.set_route('List', 'Purchase Invoice');
			}
		}
	});
}

function export_invoice_data(invoice_names) {
	frappe.call({
		method: "electronic_invoice_integration.api.export_invoice_data",
		args: {
			invoice_names: invoice_names
		},
		callback: function(r) {
			if (r.message && r.message.file_url) {
				window.open(r.message.file_url);
			}
		}
	});
}

// Initialize bulk actions
$(document).ready(function() {
	electronic_invoice_integration.bulk_actions.init();
});