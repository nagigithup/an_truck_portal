<script setup>
import { ref, watch } from "vue";
import { call, downloadFile, __ } from "../api";
import { language } from "../i18n";

const props = defineProps({ name: { type: String, required: true } });
const note = ref(null);
const loading = ref(true);
const downloading = ref(false);
const error = ref("");
const paper = ref(null);

watch([() => props.name, language], async ([name], _previous, onCleanup) => {
	let current = true;
	onCleanup(() => { current = false; });
	loading.value = true;
	note.value = null;
	error.value = "";
	try {
		const result = await call("an_truck_portal.api.delivery_notes.get_delivery_note", {
			name,
			include_print: 1,
		});
		if (current) note.value = result;
	} catch (e) {
		if (current) error.value = e.message;
	} finally {
		if (current) loading.value = false;
	}
}, { immediate: true });

async function printNote() {
	const documentPreview = paper.value;
	const images = Array.from(documentPreview.querySelectorAll("img"));
	await Promise.all(images.map((image) => image.decode().catch(() => {})));
	if (paper.value === documentPreview) window.print();
}

async function downloadPdf() {
	if (downloading.value) return;
	downloading.value = true;
	error.value = "";
	try {
		const name = note.value.name;
		await downloadFile("an_truck_portal.api.delivery_notes.download_delivery_note", {
			name,
		}, `${name.replaceAll("/", "-")}.pdf`);
	} catch (e) {
		error.value = e.message;
	} finally {
		downloading.value = false;
	}
}
</script>

<template>
	<div class="page delivery-print-page">
		<header class="page-head">
			<div>
				<router-link to="/delivery-notes">{{ __("Delivery Notes") }}</router-link>
				<h1><bdi>{{ name }}</bdi></h1>
			</div>
			<div v-if="note?.print_html" class="page-actions">
				<button type="button" class="button secondary" :disabled="downloading" @click="downloadPdf">{{ __("Download PDF") }}</button>
				<button type="button" class="button" @click="printNote">{{ __("Print") }}</button>
			</div>
		</header>
		<p v-if="error" class="notice error-notice" role="alert">{{ error }}</p>
		<div v-if="loading" class="panel empty">{{ __("Loading…") }}</div>
		<template v-else-if="note">
			<div v-if="!note.print_html" class="workspace-metrics">
				<div><small>{{ __("Posting Date") }}</small><bdi>{{ note.posting_date }}</bdi></div>
				<div><small>{{ __("Customer") }}</small><b>{{ note.customer_name || note.customer }}</b></div>
				<div><small>{{ __("VIN / Chassis Number") }}</small><bdi>{{ note.vins.join(", ") || "—" }}</bdi></div>
				<div><small>{{ __("Linked Sales Invoice") }}</small>
					<router-link v-for="invoice in note.sales_invoices" :key="invoice" :to="{ name: 'sales-invoice-detail', params: { name: invoice } }"><bdi>{{ invoice }}</bdi></router-link>
					<span v-if="!note.sales_invoices.length">—</span>
				</div>
				<div><small>{{ __("Status") }}</small><span class="badge neutral">{{ __(note.status) }}</span></div>
			</div>
			<div v-if="note.print_html" class="delivery-preview" :aria-label="__('Print Preview')">
				<div ref="paper" class="delivery-paper" v-html="note.print_html"></div>
			</div>
			<section v-else-if="note.items?.length" class="panel section-card">
				<div class="section-head"><h2>{{ __("Items") }}</h2></div>
				<div class="table-wrap">
					<table>
						<thead><tr><th>{{ __("Item") }}</th><th>{{ __("Quantity") }}</th></tr></thead>
						<tbody><tr v-for="item in note.items" :key="item.name"><td>{{ item.item }}</td><td>{{ item.quantity }}</td></tr></tbody>
					</table>
				</div>
			</section>
		</template>
	</div>
</template>

<style>
@media screen {
	.delivery-print-page .delivery-preview {
		margin-block-start: 16px;
	}
	.delivery-print-page .delivery-paper {
		min-height: 297mm;
		padding-block: 17mm;
		padding-inline: min(16mm, 5vw);
		background: white;
		box-shadow: 0 2px 18px #14213d18;
	}
}

@media print {
	body:has(.delivery-print-page .delivery-sheet) {
		margin: 0;
		background: white;
	}
	.shell:has(.delivery-print-page .delivery-sheet) > :not(.main),
	.shell:has(.delivery-print-page .delivery-sheet) > .main > :not(#main-content),
	.shell:has(.delivery-print-page .delivery-sheet) #main-content > :not(.delivery-print-page),
	.delivery-print-page:has(.delivery-sheet) > :not(.delivery-preview) {
		display: none !important;
	}
	.shell:has(.delivery-print-page .delivery-sheet),
	.shell:has(.delivery-print-page .delivery-sheet) > .main,
	.delivery-print-page:has(.delivery-sheet) {
		min-height: 0;
		max-width: none;
		margin: 0;
		padding: 0;
	}
}
</style>
