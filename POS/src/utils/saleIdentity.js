const STORAGE_KEY = "moldova_pos_unfinished_sale";
export const SALE_WAIT_MS = 300000;

export function cartFingerprint(items, total) {
	const rows = (items || [])
		.map((item) => ({
			code: item.item_code || item.code || "",
			qty: Number(item.quantity || item.qty || 0),
			rate: Number(item.rate || item.price || 0),
			amount: Number(
				item.amount != null
					? item.amount
					: Number(item.quantity || item.qty || 0) * Number(item.rate || 0),
			),
		}))
		.sort((left, right) => JSON.stringify(left).localeCompare(JSON.stringify(right)));
	return JSON.stringify({
		amount: Number(total || 0),
		items: rows,
	});
}

export function loadSaleIdentity() {
	try {
		const raw = sessionStorage.getItem(STORAGE_KEY);
		return raw ? JSON.parse(raw) : null;
	} catch (error) {
		return null;
	}
}

export function saveSaleIdentity(identity) {
	if (!identity) {
		clearSaleIdentity();
		return;
	}
	sessionStorage.setItem(STORAGE_KEY, JSON.stringify(identity));
}

export function clearSaleIdentity() {
	sessionStorage.removeItem(STORAGE_KEY);
}

export function matchingSaleIdentity(items, total) {
	const saved = loadSaleIdentity();
	if (!saved?.fingerprint) return null;
	if (saved.fingerprint !== cartFingerprint(items, total)) return null;
	return saved;
}
