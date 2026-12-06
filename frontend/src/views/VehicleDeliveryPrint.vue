<script setup>
import { computed, ref, watch } from "vue";
import { call, downloadFile, __ } from "../api";
import { language } from "../i18n";

const props = defineProps({ name: { type: String, required: true } });
const note = ref(null);
const format = ref("");
const loading = ref(true);
const previewReady = ref(false);
const downloading = ref(false);
const error = ref("");
const preview = ref(null);

const printArgs = computed(() => ({
	doctype: "Delivery Note",
	name: note.value?.name,
	format: format.value,
	no_letterhead: 0,
	...(note.value?.letterhead ? { letterhead: note.value.letterhead } : {}),
}));

const previewUrl = computed(() =>
	format.value ? `/printview?${new URLSearchParams({ ...printArgs.value, _lang: language.value })}` : "",
);

watch(previewUrl, () => { previewReady.value = false; });

watch(() => props.name, async (name, _previous, onCleanup) => {
	let current = true;
	onCleanup(() => { current = false; });
	loading.value = true;
	note.value = null;
	format.value = "";
	error.value = "";
	try {
		const result = await call("an_truck_portal.api.delivery_notes.get_delivery_note", { name });
		if (!current) return;
		note.value = result;
		if (result.can_print) {
			const options = await call("an_truck_portal.api.sales.get_sales_print_options", {
				doctype: "Delivery Note",
				document: name,
			});
			if (current) format.value = options.default_format;
		}
	} catch (e) {
		if (current) error.value = e.message;
	} finally {
		if (current) loading.value = false;
	}
}, { immediate: true });

function printNote() {
	preview.value?.contentWindow?.print();
}

function previewLoaded() {
	previewReady.value = Boolean(preview.value?.contentDocument?.querySelector(".print-format"));
}

async function downloadPdf() {
	if (downloading.value) return;
	downloading.value = true;
	error.value = "";
	try {
		await downloadFile("frappe.utils.print_format.download_pdf", {
			...printArgs.value,
			language: language.value,
		}, `${note.value.name.replaceAll("/", "-")}.pdf`);
	} catch (e) {
		error.value = e.message;
	} finally {
		downloading.value = false;
	}
}
</script>

<template>
	<div class="page">
		<header class="page-head">
			<div>
				<router-link to="/delivery-notes">{{ __("Delivery Notes") }}</router-link>
				<h1><bdi>{{ name }}</bdi></h1>
			</div>
			<div v-if="format" class="page-actions">
				<button type="button" class="button secondary" :disabled="downloading" @click="downloadPdf">{{ __("Download PDF") }}</button>
				<button type="button" class="button" :disabled="!previewReady" @click="printNote">{{ __("Print") }}</button>
			</div>
		</header>
		<p v-if="error" class="notice error-notice" role="alert">{{ error }}</p>
		<div v-if="loading" class="panel empty">{{ __("Loading…") }}</div>
		<template v-else-if="note">
			<div class="workspace-metrics">
				<div><small>{{ __("Posting Date") }}</small><bdi>{{ note.posting_date }}</bdi></div>
				<div><small>{{ __("Customer") }}</small><b>{{ note.customer_name || note.customer }}</b></div>
				<div><small>{{ __("VIN / Chassis Number") }}</small><bdi>{{ note.vins.join(", ") || "—" }}</bdi></div>
				<div><small>{{ __("Linked Sales Invoice") }}</small>
					<router-link v-for="invoice in note.sales_invoices" :key="invoice" :to="{ name: 'sales-invoice-detail', params: { name: invoice } }"><bdi>{{ invoice }}</bdi></router-link>
					<span v-if="!note.sales_invoices.length">—</span>
				</div>
				<div><small>{{ __("Status") }}</small><span class="badge neutral">{{ __(note.status) }}</span></div>
			</div>
			<div v-if="previewUrl" class="panel delivery-preview">
				<iframe ref="preview" :src="previewUrl" :title="__('Print Preview')" @load="previewLoaded"></iframe>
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

<style scoped>
.delivery-preview {
	margin-block-start: 16px;
	overflow: hidden;
}
.delivery-preview iframe {
	display: block;
	width: 100%;
	height: 75vh;
	border: 0;
	background: white;
}
</style>
