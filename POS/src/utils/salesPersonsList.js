/**
 * Sales persons list for the item-level picker (EditItemDialog).
 *
 * Online: fetched from the server once per POS Profile per session and kept in
 * memory, instead of on every dialog open.
 * Offline, or when the server call fails: the IndexedDB copy maintained by
 * posSync / PaymentDialog. A failed or offline load is not memoised, so the
 * next open retries the server.
 */
import { call } from "@/utils/apiWrapper";
import { isOffline } from "@/utils/offline/offlineState";
import { shiftState } from "@/composables/useShift";

const sessionCache = new Map();

function filterByShiftSalesPersons(list) {
	const rows = shiftState.value?.pos_opening_shift?.sales_persons || [];
	const allowed = rows.map((r) => r.sales_person).filter(Boolean);
	if (allowed.length === 0) return list;
	return list.filter((person) => allowed.includes(person.name));
}

async function readOfflineCopy(posProfile) {
	try {
		const { getCachedSalesPersons } = await import("@/utils/offline/cache");
		return (await getCachedSalesPersons(posProfile)) || [];
	} catch {
		return [];
	}
}

async function fetchFromServer(posProfile) {
	try {
		const result = await call("pos_next.api.pos_profile.get_sales_persons", {
			pos_profile: posProfile,
		});
		return result?.message || result || [];
	} catch (error) {
		sessionCache.delete(posProfile);
		console.error("Failed to load sales persons:", error);
		return readOfflineCopy(posProfile);
	}
}

/**
 * @param {string} posProfile - POS Profile name
 * @returns {Promise<Array>} sales persons (name, sales_person_name, commission_rate, employee)
 */
export async function loadSalesPersonsForProfile(posProfile) {
	if (!posProfile) return [];
	if (sessionCache.has(posProfile)) {
		return filterByShiftSalesPersons(await sessionCache.get(posProfile));
	}
	if (isOffline()) {
		return filterByShiftSalesPersons(await readOfflineCopy(posProfile));
	}

	const pending = fetchFromServer(posProfile);
	sessionCache.set(posProfile, pending);
	return filterByShiftSalesPersons(await pending);
}

/** Forget the in-memory list (e.g. after a POS Profile switch or in tests). */
export function clearSalesPersonsSessionCache() {
	sessionCache.clear();
}
