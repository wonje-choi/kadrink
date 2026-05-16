/**
 * 전통주 쇼핑몰 컴플라이언스/배지/고지 헬퍼
 * ----------------------------------------------------------
 * - 상품의 법적 분류, 배송 가능 여부, 판매 승인 상태를
 *   UI에 일관된 문구/색상으로 노출하기 위한 정규화 모듈.
 * - 사용자 노출 가능 여부, 모의 기능 안내, 컴플라이언스
 *   고지 문구를 한 곳에서 관리한다.
 */

export type Liquor = {
    id: string;
    name?: string;
    legal_category?: string;
    delivery_available?: boolean | number | string;
    sale_approval_status?: string;
    [key: string]: any;
};

export type Badge = {
    label: string;
    /** Tailwind 색상 토큰 (bg/text 클래스 그대로 사용) */
    bg: string;
    text: string;
    /** 사용자 노출 시 강조할지 (true면 진한 색) */
    strong?: boolean;
};

const truthy = (v: any) =>
    v === true || v === 1 || v === "1" || v === "true" || v === "True";

// =====================================================================
// 사용자 노출 필터
// =====================================================================
export function isUserVisible(item: Liquor): boolean {
    return (item?.sale_approval_status || "").toLowerCase() === "approved";
}

export function filterApproved<T extends Liquor>(items: T[]): T[] {
    return (items || []).filter(isUserVisible);
}

// =====================================================================
// 배지
// =====================================================================
export function legalBadge(item: Liquor): Badge {
    switch (item?.legal_category) {
        case "민속주":
            return { label: "민속주", bg: "bg-emerald-50", text: "text-emerald-700", strong: true };
        case "지역특산주":
            return { label: "지역특산주", bg: "bg-amber-50", text: "text-amber-700", strong: true };
        case "일반주류":
            return { label: "일반주류", bg: "bg-zinc-100", text: "text-zinc-600" };
        case "검토필요":
            return { label: "검토 필요", bg: "bg-rose-50", text: "text-rose-600" };
        default:
            return { label: item?.legal_category || "기타", bg: "bg-zinc-100", text: "text-zinc-600" };
    }
}

export function deliveryBadge(item: Liquor): Badge {
    if (truthy(item?.delivery_available)) {
        return { label: "택배 가능", bg: "bg-indigo-50", text: "text-indigo-700", strong: true };
    }
    return { label: "택배 불가", bg: "bg-zinc-100", text: "text-zinc-500" };
}

export function saleStatusBadge(item: Liquor): Badge {
    switch ((item?.sale_approval_status || "").toLowerCase()) {
        case "approved":
            return { label: "판매 가능", bg: "bg-emerald-50", text: "text-emerald-700" };
        case "pending":
            return { label: "검토 중", bg: "bg-amber-50", text: "text-amber-700" };
        case "rejected":
            return { label: "판매 보류", bg: "bg-rose-50", text: "text-rose-700" };
        default:
            return { label: "상태 미정", bg: "bg-zinc-100", text: "text-zinc-500" };
    }
}

/** 상품 카드/목록에서 동시에 표시할 배지 모음 */
export function summaryBadges(item: Liquor): Badge[] {
    return [legalBadge(item), deliveryBadge(item)];
}

// =====================================================================
// 안내 문구
// =====================================================================
export const ALCOHOL_WARNINGS: string[] = [
    "본 서비스는 만 19세 이상만 이용할 수 있습니다. 청소년에게 술을 판매하지 않습니다.",
    "지나친 음주는 뇌졸중, 기억력 손상이나 치매를 유발할 수 있으며, 임신 중 음주는 기형아 출생 위험을 높입니다.",
];

export const PLATFORM_DISCLAIMERS: string[] = [
    "본 플랫폼은 「전통주 등의 산업진흥에 관한 법률」상 민속주·지역특산주 중심으로 운영됩니다.",
    "실제 결제 및 배송은 법률 검토 전까지 모의(Mock) 기능으로 동작합니다.",
    "주류 통신판매 및 판매업면허 보유 여부는 판매자별로 별도 확인이 필요합니다.",
];

export const MOCK_NOTICE = "이 기능은 모의(Mock) 기능입니다. 실제 결제/배송은 발생하지 않습니다.";

/**
 * 상품 상세 하단에 일괄 노출할 컴플라이언스 안내 문구.
 * 상품의 법적 분류와 승인 상태에 따라 안내 문구를 동적으로 구성한다.
 */
export function complianceNotice(item: Liquor): string[] {
    const out: string[] = [];
    if (item?.legal_category === "민속주" || item?.legal_category === "지역특산주") {
        out.push("본 상품은 전통주(민속주/지역특산주)로, 법적 허용 범위 내에서 통신판매가 가능합니다.");
    } else {
        out.push("본 상품의 통신판매 허용 여부는 별도 확인이 필요합니다.");
    }
    if (truthy(item?.delivery_available)) {
        out.push("택배 배송 가능 상품이지만, 실제 결제·배송은 모의 기능으로 동작합니다.");
    } else {
        out.push("이 상품은 현재 온라인 택배 배송 대상이 아닙니다.");
    }
    out.push("실제 구매 전 판매자의 주류 판매업면허 및 통신판매 승인 상태를 반드시 확인하세요.");
    return out;
}
