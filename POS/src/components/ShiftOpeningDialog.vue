<template>
	<Dialog v-model="open" :options="{ title: __('Open POS Shift'), size: 'xl' }">
		<template #body-content>
			<div class="flex flex-col gap-6">
				<!-- Step 1: Select POS Profile -->
				<div v-if="step === 1" class="flex flex-col gap-4">
					<div>
						<label class="block text-sm font-medium text-gray-700 mb-2 text-start">
							{{ __("Select POS Profile") }}
						</label>
						<div v-if="profilesResource.loading" class="text-center py-4">
							<div
								class="inline-block animate-spin rounded-full h-8 w-8 border-b-2 border-blue-600"
							></div>
						</div>
						<div
							v-else-if="profilesResource.data && profilesResource.data.length > 0"
							class="grid grid-cols-1 gap-3"
						>
							<div
								v-for="profile in profilesResource.data"
								:key="profile.name"
								@click="selectPosProfile(profile)"
								:class="[
									'p-4 border rounded-lg cursor-pointer transition-all',
									selectedProfile?.name === profile.name
										? 'border-blue-500 bg-blue-50 ring-2 ring-blue-500'
										: 'border-gray-200 hover:border-blue-300 hover:bg-gray-50',
								]"
							>
								<div class="flex justify-between items-start">
									<div class="text-start">
										<h3 class="font-medium text-gray-900">
											{{ profile.name }}
										</h3>
										<p class="text-sm text-gray-500 mt-1">
											{{ profile.company }}
										</p>
									</div>
									<span
										class="text-xs text-gray-500 bg-gray-100 px-2 py-1 rounded"
									>
										{{ profile.currency }}
									</span>
								</div>
							</div>
						</div>
						<div v-else class="text-center py-8 text-gray-500">
							<p>
								{{
									__(
										"No POS Profiles available. Please contact your administrator."
									)
								}}
							</p>
						</div>
					</div>

					<div v-if="profilesResource.error" class="rounded-md bg-red-50 p-4">
						<p class="text-sm text-red-800">{{ profilesResource.error }}</p>
					</div>

					<!-- Sales Persons selection for the shift -->
					<section v-if="showShiftSalesPersons" class="border-t pt-4">
						<label class="block text-sm font-medium text-gray-700 mb-2 text-start">
							{{ __("Select Sales Persons for this Shift") }}
						</label>
						<div v-if="salesPersonsResource.loading" class="text-center py-4">
							<div
								class="inline-block animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"
							></div>
						</div>
						<div
							v-else-if="shiftSalesPersons.length > 0"
							class="grid grid-cols-1 gap-3 max-h-56 overflow-y-auto"
						>
							<label
								v-for="person in shiftSalesPersons"
								:key="person.name"
								class="flex cursor-pointer items-start gap-3 rounded-lg border border-gray-200 p-3 transition-colors hover:border-gray-300 hover:bg-gray-50"
							>
								<input
									type="checkbox"
									:checked="selectedSalesPersonNames.includes(person.name)"
									@change="toggleSalesPerson(person.name)"
									class="mt-0.5 rounded border-gray-300 text-blue-600 focus:ring-blue-500"
								/>
								<span class="text-start">
									<h3 class="font-medium text-gray-900">
										{{ person.sales_person_name || person.name }}
									</h3>
								</span>
							</label>
						</div>
						<div v-else class="text-center py-3 text-sm text-gray-500">
							{{ __("No sales persons available") }}
						</div>
					</section>
				</div>

				<!-- Step 2: Enter Opening Balances -->
				<div v-if="step === 2" class="flex flex-col gap-4">
					<div class="mb-4">
						<div class="flex items-center justify-between">
							<div class="text-start">
								<h3 class="font-medium text-gray-900">
									{{ selectedProfile?.name }}
								</h3>
								<p class="text-sm text-gray-500">{{ selectedProfile?.company }}</p>
							</div>
							<Button variant="subtle" @click="step = 1">{{
								__("Change Profile")
							}}</Button>
						</div>
					</div>

					<div>
						<label class="block text-sm font-medium text-gray-700 mb-3 text-start">
							{{ __("Opening Balance (Optional)") }}
						</label>

						<div v-if="dialogDataResource.loading" class="text-center py-4">
							<div
								class="inline-block animate-spin rounded-full h-6 w-6 border-b-2 border-blue-600"
							></div>
						</div>

						<div v-else-if="cashPaymentMethods.length > 0" class="flex flex-col gap-3">
							<div
								v-for="method in cashPaymentMethods"
								:key="method.name"
								class="flex items-center gap-3 p-3 border rounded-lg"
							>
								<div class="flex-1 text-start">
									<label class="text-sm font-medium text-gray-700">
										{{ __(method.display_name || method.mode_of_payment) }}
									</label>
								</div>
								<div class="w-32">
									<Input
										v-model="openingBalances[method.mode_of_payment]"
										type="number"
										placeholder="0.00"
										step="0.01"
										min="0"
									/>
								</div>
							</div>
						</div>

						<div v-else class="text-center py-4 text-gray-500">
							<p class="text-sm">
								{{ __("No payment methods configured for this POS Profile") }}
							</p>
						</div>
					</div>

					<div v-if="dialogDataResource.error" class="rounded-md bg-red-50 p-4">
						<p class="text-sm text-red-800">{{ dialogDataResource.error }}</p>
					</div>

					<div v-if="createShiftResource.error" class="rounded-md bg-red-50 p-4">
						<p class="text-sm text-red-800">{{ createShiftResource.error }}</p>
					</div>
				</div>

				<!-- Step 3: Resume or Open New -->
				<div v-if="step === 3" class="flex flex-col gap-4">
					<div class="text-center">
						<div
							class="mx-auto flex items-center justify-center h-12 w-12 rounded-full bg-blue-100 mb-4"
						>
							<svg
								class="h-6 w-6 text-blue-600"
								fill="none"
								stroke="currentColor"
								viewBox="0 0 24 24"
							>
								<path
									stroke-linecap="round"
									stroke-linejoin="round"
									stroke-width="2"
									d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
								/>
							</svg>
						</div>
						<h3 class="text-lg font-medium text-gray-900 mb-2">
							{{ __("Existing Shift Found") }}
						</h3>
						<p class="text-sm text-gray-500 mb-6">
							{{
								__(
									"You have an open shift. Would you like to resume it or close it and open a new one?"
								)
							}}
						</p>

						<div v-if="existingShift" class="bg-gray-50 rounded-lg p-4 mb-6">
							<div class="text-sm text-gray-600">
								<TranslatedHTML
									:tag="'p'"
									:inner="
										__('&lt;strong&gt;POS Profile:&lt;/strong&gt; {0}', [
											existingShift.pos_profile?.name,
										])
									"
								/>
								<div class="h-2"></div>
								<TranslatedHTML
									:tag="'p'"
									:inner="
										__('&lt;strong&gt;Opened:&lt;/strong&gt; {0}', [
											formatDateTime(
												existingShift.pos_opening_shift?.period_start_date
											),
										])
									"
								/>
							</div>
						</div>

						<div class="flex gap-3 justify-center">
							<Button variant="solid" theme="blue" @click="resumeShift">
								{{ __("Resume Shift") }}
							</Button>
							<Button
								variant="subtle"
								theme="gray"
								@click="closeAndOpenNew"
								:disabled="closingExistingShift"
							>
								{{ __("Close & Open New") }}
							</Button>
						</div>
					</div>
				</div>
			</div>
		</template>

		<template #actions>
			<div class="flex justify-between w-full">
				<Button v-if="step > 1 && step !== 3" variant="subtle" @click="step--">
					{{ __("Back") }}
				</Button>
				<div v-else></div>

				<div class="flex gap-2">
					<Button
						variant="subtle"
						@click="closeDialog('cancelled')"
						:disabled="createShiftResource.loading"
					>
						{{ __("Cancel") }}
					</Button>
					<Button
						v-if="step === 1"
						variant="solid"
						theme="blue"
						@click="nextStep"
						:disabled="!canProceedStep1"
					>
						{{ __("Next") }}
					</Button>
					<Button
						v-if="step === 2"
						variant="solid"
						theme="blue"
						@click="openShift"
						:loading="createShiftResource.loading"
					>
						{{ __("Open Shift") }}
					</Button>
				</div>
			</div>
		</template>
	</Dialog>

	<ShiftClosingDialog
		v-if="existingShift"
		v-model="showClosingDialog"
		:opening-shift="existingShift?.pos_opening_shift?.name"
		@shift-closed="handleExistingShiftClosed"
	/>
</template>

<script setup>
import { Button, Dialog, Input } from "frappe-ui";
import { createResource } from "frappe-ui";
import { computed, ref, watch } from "vue";
import { useShift } from "../composables/useShift";
import { useFormatters } from "../composables/useFormatters";
import ShiftClosingDialog from "./ShiftClosingDialog.vue";
import TranslatedHTML from "./common/TranslatedHTML.vue";

const props = defineProps({
	modelValue: Boolean,
});

const emit = defineEmits(["update:modelValue", "shift-opened", "dialog-closed"]);

const open = computed({
	get: () => props.modelValue,
	set: (value) => emit("update:modelValue", value),
});

const { createOpeningShift, getOpeningDialogData, checkOpeningShift } = useShift();
const { formatDateTime } = useFormatters();

const step = ref(1);
const selectedProfile = ref(null);
const openingBalances = ref({});
const shiftSalesPersons = ref([]);
const selectedSalesPersonNames = ref([]);
const existingShift = ref(null);
const showClosingDialog = ref(false);
const closingExistingShift = ref(false);
const restartProfileName = ref(null);

// Get POS Profiles
const profilesResource = createResource({
	url: "pos_next.api.pos_profile.get_pos_profiles",
	auto: false,
});

// Get Sales Persons for selected POS Profile
const salesPersonsResource = createResource({
	url: "pos_next.api.pos_profile.get_sales_persons",
	auto: false,
	onSuccess(data) {
		const list = data?.message || data || [];
		shiftSalesPersons.value = list;
		selectedSalesPersonNames.value = list
			.filter((p) => p.is_current_user)
			.map((p) => p.name);
	},
	onError() {
		shiftSalesPersons.value = [];
	},
});

const showShiftSalesPersons = computed(() => {
	const mode = selectedProfile.value?.enable_sales_persons;
	return Boolean(selectedProfile.value && mode && mode !== "Disabled");
});

const canProceedStep1 = computed(() => {
	if (!selectedProfile.value) return false;
	if (
		showShiftSalesPersons.value &&
		(salesPersonsResource.loading || selectedSalesPersonNames.value.length === 0)
	) {
		return false;
	}
	return true;
});

// Get dialog data (payment methods)
const dialogDataResource = createResource({
	url: "pos_next.api.shifts.get_opening_dialog_data",
	auto: false,
});

// Create shift resource
const createShiftResource = createOpeningShift;

// Computed payment methods for selected profile
const paymentMethods = computed(() => {
	if (!dialogDataResource.data || !selectedProfile.value) return [];

	return (dialogDataResource.data.payments_method || []).filter(
		(method) => method.parent === selectedProfile.value.name
	);
});

const cashMode = computed(
	() => selectedProfile.value?.posa_cash_mode_of_payment || "Cash"
);

const cashPaymentMethods = computed(() =>
	paymentMethods.value.filter((method) => method.mode_of_payment === cashMode.value)
);

// Watch dialog open state
// Use { immediate: true } to ensure initDialog runs even when
// the component mounts with open already true (e.g., after logout with dialog open)
watch(
	open,
	(isOpen) => {
		if (isOpen) {
			initDialog();
		} else {
			resetDialog();
		}
	},
	{ immediate: true }
);

watch(showClosingDialog, (isOpen) => {
	closingExistingShift.value = isOpen;
	if (!isOpen && existingShift.value) {
		restartProfileName.value = null;
	}
});

async function initDialog() {
	step.value = 1;
	selectedProfile.value = null;
	existingShift.value = null;
	openingBalances.value = {};
	dialogDataResource.reset();

	try {
		// Await profile fetch to ensure data is loaded before proceeding
		await profilesResource.fetch();

		// Check if user already has an open shift
		const checkResult = await checkOpeningShift.fetch();
		if (checkResult) {
			existingShift.value = checkResult;
			step.value = 3;
		}
	} catch (error) {
		console.error("Error initializing shift dialog:", error);
		// Error will be displayed via profilesResource.error in the UI
	}
}

function resetDialog() {
	step.value = 1;
	selectedProfile.value = null;
	openingBalances.value = {};
	shiftSalesPersons.value = [];
	selectedSalesPersonNames.value = [];
	existingShift.value = null;
	profilesResource.reset();
	salesPersonsResource.reset();
	dialogDataResource.reset();
	createShiftResource.reset();
}

function selectPosProfile(profile) {
	selectedProfile.value = profile;
	shiftSalesPersons.value = [];
	selectedSalesPersonNames.value = [];
	if (profile?.enable_sales_persons && profile.enable_sales_persons !== "Disabled") {
		salesPersonsResource.fetch({ pos_profile: profile.name });
	}
}

function toggleSalesPerson(name) {
	const idx = selectedSalesPersonNames.value.indexOf(name);
	if (idx === -1) {
		selectedSalesPersonNames.value.push(name);
	} else {
		selectedSalesPersonNames.value.splice(idx, 1);
	}
}

async function nextStep() {
	if (step.value === 1 && selectedProfile.value) {
		await dialogDataResource.fetch();
		step.value = 2;
	}
}

async function openShift() {
	if (!selectedProfile.value) return;

	// Prepare balance details
	const balance_details = paymentMethods.value.map((method) => ({
		mode_of_payment: method.mode_of_payment,
		opening_amount:
			method.mode_of_payment === cashMode.value
				? Number.parseFloat(openingBalances.value[method.mode_of_payment] || 0)
				: 0,
	}));

	try {
		await createShiftResource.submit({
			pos_profile: selectedProfile.value.name,
			company: selectedProfile.value.company,
			balance_details,
			sales_persons: selectedSalesPersonNames.value,
		});

		emit("shift-opened");
		closeDialog("shift-opened");
	} catch (error) {
		console.error("Error opening shift:", error);
	}
}

function resumeShift() {
	emit("shift-opened");
	closeDialog("resumed");
}

function closeAndOpenNew() {
	if (!existingShift.value?.pos_opening_shift?.name) {
		return;
	}

	restartProfileName.value = existingShift.value.pos_profile?.name || null;
	showClosingDialog.value = true;
}

function closeDialog(reason) {
	open.value = false;
	emit("dialog-closed", { reason });
}

async function handleExistingShiftClosed() {
	showClosingDialog.value = false;
	const profileToRestore = restartProfileName.value;
	restartProfileName.value = null;
	existingShift.value = null;
	step.value = 1;
	openingBalances.value = {};

	await checkOpeningShift.fetch();

	if (!profilesResource.data || profilesResource.data.length === 0) {
		await profilesResource.fetch();
	}

	if (profileToRestore) {
		const matchedProfile = profilesResource.data?.find(
			(profile) => profile.name === profileToRestore
		);

		if (matchedProfile) {
			selectedProfile.value = matchedProfile;
			await dialogDataResource.fetch();
			step.value = 2;
		}
	}
}
</script>
