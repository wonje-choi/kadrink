/**
 * 전통주 도메인 공통 상수
 * - 카테고리 / 법적 분류 / 지역 / 도수·가격 슬라이더 기본값
 */

export const CATEGORIES: string[] = [
    "탁주/막걸리",
    "약주",
    "청주",
    "과실주",
    "증류식 소주",
    "리큐르/기타주류",
];

export const LEGAL_CATEGORIES: string[] = [
    "민속주",
    "지역특산주",
    "일반주류",
    "검토필요",
];

export const REGIONS: string[] = [
    "서울", "경기", "강원", "충청", "전라", "경상", "제주",
];

export const TASTE_OPTIONS = [
    { value: "sweet", label: "단맛" },
    { value: "balanced", label: "밸런스" },
    { value: "dry", label: "드라이" },
];

export const ABV_OPTIONS = [
    { value: "low", label: "낮은 도수 (8% 이하)" },
    { value: "mid", label: "중간 도수 (8~20%)" },
    { value: "high", label: "높은 도수 (20% 이상)" },
];

export const PAIRING_TAGS: string[] = [
    "한식", "전/부침", "회·해산물", "보쌈·족발",
    "치즈·디저트", "육류", "한정식",
];

export const SORT_OPTIONS = [
    { value: "popular", label: "인기순" },
    { value: "latest", label: "최신순" },
    { value: "price_asc", label: "가격 낮은순" },
    { value: "price_desc", label: "가격 높은순" },
    { value: "rating", label: "평점순" },
];

export const NEWS_TYPES: string[] = [
    "신상품", "양조장", "정책", "축제", "수상",
];
