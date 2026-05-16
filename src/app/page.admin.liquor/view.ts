import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { CATEGORIES, LEGAL_CATEGORIES, REGIONS } from '@wiz/libs/portal/liquor/constants';

declare const wiz: any;

const STATUSES = [
    { value: '', label: '전체' },
    { value: 'approved', label: '판매 승인' },
    { value: 'pending', label: '검토 대기' },
    { value: 'rejected', label: '판매 불가' },
];

const EMPTY = () => ({
    id: '',
    name: '',
    brewery_id: '',
    category: '탁주/막걸리',
    legal_category: '지역특산주',
    abv: 6,
    volume: 750,
    price: 0,
    region: '서울',
    taste_sweet: 3,
    taste_acidity: 3,
    taste_body: 3,
    description: '',
    ingredients: '',
    production_method: '',
    storage: '',
    stock: 0,
    pairing: '',
    image_url: '',
    image_source_url: '',
    image_license: '',
    image_license_url: '',
    image_author: '',
    image_provider: '',
    delivery_available: true,
    sale_approval_status: 'pending',
});

export class Component implements OnInit {
    public categories = CATEGORIES;
    public legals = LEGAL_CATEGORIES;
    public regions = REGIONS;
    public statuses = STATUSES;

    public filter = { text: '', category: '', status: '' };
    public rows: any[] = [];
    public total = 0;
    public page = 1;
    public dump = 20;

    public breweries: any[] = [];
    public showForm = false;
    public form: any = EMPTY();
    public editBusy = false;
    public editingId = '';
    public formImageFailed = false;
    public formPreviewUrl = '';
    public imageBusy = false;
    public officialBusy = false;
    public showCandidates = false;
    public officialCandidates: any[] = [];
    public officialCandidateNotice = '';
    private editRequestSeq = 0;

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        await this.load();
    }

    public async load() {
        const r = await wiz.call('list_items', { ...this.filter, page: this.page, dump: this.dump });
        if (r?.code === 200) {
            this.rows = r.data.rows || [];
            this.total = r.data.total || 0;
            this.breweries = r.data.breweries || [];
        }
        await this.service.render();
    }

    public async onSearch() {
        this.page = 1;
        await this.load();
    }

    public openCreate() {
        this.applyForm(EMPTY());
        if (this.breweries.length) this.form.brewery_id = this.breweries[0].id;
        this.editBusy = false;
        this.editingId = '';
        this.showForm = true;
        void this.service.render();
    }

    public async openEdit(item: any) {
        if (!item?.id || this.editBusy) return;

        const requestSeq = ++this.editRequestSeq;
        this.editBusy = true;
        this.editingId = item.id;
        this.applyForm({ ...EMPTY(), ...item });
        this.showForm = true;
        await this.service.render();

        const r = await wiz.call('get_item', { id: item.id });
        if (requestSeq !== this.editRequestSeq) return;

        this.editBusy = false;
        if (r?.code === 200) {
            this.applyForm({ ...EMPTY(), ...r.data.item });
        } else {
            this.showForm = false;
            await this.service.alert.show({ title: '오류', message: r?.data?.message || '상품 정보를 불러오지 못했습니다.' });
        }
        this.editingId = '';
        await this.service.render();
    }

    public closeForm(event?: Event) {
        if (event) {
            event.preventDefault();
            event.stopPropagation();
        }
        this.editRequestSeq += 1;
        this.showForm = false;
        this.editBusy = false;
        this.editingId = '';
        this.formImageFailed = false;
        this.formPreviewUrl = '';
        void this.service.render();

        setTimeout(async () => {
            if (this.showForm) return;
            this.form = EMPTY();
            await this.service.render();
        }, 0);
    }

    public async save() {
        if (!this.form.name || !this.form.brewery_id || !this.form.price) {
            await this.service.alert.show({ title: '필수 입력', message: '이름/양조장/가격은 필수입니다.' });
            return;
        }
        if (this.form.legal_category === '일반주류' && this.form.sale_approval_status === 'approved') {
            await this.service.alert.show({
                title: '법적 검토 필요',
                message: '일반주류는 통신판매가 제한됩니다. 판매승인 대신 검토대기/판매불가로 저장해주세요.',
            });
            return;
        }
        const payload: any = { ...this.form, delivery_available: this.form.delivery_available ? 'true' : 'false' };
        const r = await wiz.call('save_item', payload);
        if (r?.code === 200) {
            this.closeForm();
            await this.load();
            await this.service.alert.show({ title: '저장됨', message: '상품이 저장되었습니다.' });
        } else {
            await this.service.alert.show({ title: '오류', message: r?.data?.message || '저장 실패' });
        }
    }

    public async crawlImages(overwrite = false) {
        if (this.imageBusy) return;
        const ok = await this.service.alert.show({
            title: 'CC0/퍼블릭 도메인 이미지 수집',
            message: overwrite
                ? '판매 승인 상품의 기존 이미지를 포함해 Wikimedia Commons CC0/퍼블릭 도메인 이미지를 다시 적용할까요?'
                : '이미지가 없는 판매 승인 상품에만 Wikimedia Commons CC0/퍼블릭 도메인 이미지를 적용할까요?',
            action: { cancel: '취소', actionBtn: '수집하기' },
        });
        if (!ok) return;

        this.imageBusy = true;
        await this.service.render();
        const r = await wiz.call('crawl_images', { overwrite: overwrite ? 'true' : 'false', limit: 50 });
        this.imageBusy = false;

        if (r?.code === 200) {
            await this.load();
            await this.service.alert.show({
                title: '이미지 적용 완료',
                message: `${r.data.message || '이미지 수집 완료'} / 대상 ${r.data.total || 0}건, 건너뜀 ${r.data.skipped || 0}건`,
            });
        } else {
            await this.service.alert.show({ title: '이미지 수집 실패', message: r?.data?.message || '이미지를 수집하지 못했습니다.' });
            await this.service.render();
        }
    }

    public async findOfficialImageCandidates() {
        if (this.officialBusy) return;
        const ok = await this.service.alert.show({
            title: '공식 홈페이지 이미지 후보 수집',
            message: '양조장 홈페이지 이미지는 저작권이 남아있을 수 있어 자동 적용하지 않습니다. 사용 허락 확인용 후보만 수집할까요?',
            action: { cancel: '취소', actionBtn: '후보 수집' },
        });
        if (!ok) return;

        this.officialBusy = true;
        await this.service.render();
        const r = await wiz.call('official_image_candidates', { limit: 40 });
        this.officialBusy = false;

        if (r?.code === 200) {
            this.officialCandidates = r.data.candidates || [];
            this.officialCandidateNotice = r.data.legal_notice || '';
            this.showCandidates = true;
            await this.service.render();
            if (!this.officialCandidates.length) {
                await this.service.alert.show({
                    title: '후보 없음',
                    message: `확인 ${r.data.checked || 0}건 / 공식 홈페이지 또는 관련 이미지 후보가 없습니다.`,
                });
            }
        } else {
            await this.service.alert.show({ title: '후보 수집 실패', message: r?.data?.message || '공식 홈페이지 후보를 수집하지 못했습니다.' });
            await this.service.render();
        }
    }

    public closeCandidates() {
        this.showCandidates = false;
    }

    public candidateImage(item: any) {
        if (!item || item._imageFailed) return '';
        return item.image_url || '';
    }

    public markCandidateImageFailed(item: any) {
        if (item) item._imageFailed = true;
    }

    public async useOfficialCandidate(candidate: any) {
        const ok = await this.service.alert.show({
            title: '사용 허락 확인',
            message: '해당 이미지의 저작권자 또는 양조장으로부터 상업적 이용 허락을 확보한 경우에만 상품 수정 폼에 입력합니다.',
            action: { cancel: '취소', actionBtn: '허락 확인됨' },
        });
        if (!ok) return;

        await this.openEdit({ id: candidate.product_id });
        this.form.image_url = candidate.image_url || '';
        this.form.image_source_url = candidate.source_page_url || candidate.website_url || '';
        this.form.image_license = candidate.image_license || '권리자 사용 허락 필요';
        this.form.image_license_url = '';
        this.form.image_author = candidate.image_author || candidate.brewery_name || '';
        this.form.image_provider = candidate.image_provider || '양조장 공식 홈페이지 후보';
        this.formPreviewUrl = this.form.image_url || '';
        this.formImageFailed = false;
        this.showCandidates = false;
        await this.service.render();
    }

    public async setStatus(item: any, status: string) {
        const r = await wiz.call('set_status', { id: item.id, status });
        if (r?.code === 200) {
            item.sale_approval_status = status;
            await this.service.render();
        }
    }

    public async remove(item: any) {
        const ok = await this.service.alert.show({
            title: '삭제 확인',
            message: `'${item.name}' 상품을 삭제할까요?`,
            action: { name: '삭제', class: 'btn-danger' }, cancel: '취소',
        });
        if (!ok) return;
        const r = await wiz.call('delete_item', { id: item.id });
        if (r?.code === 200) await this.load();
    }

    public formatPrice(p: any) { return p ? Number(p).toLocaleString('ko-KR') + '원' : '-'; }
    public applyForm(data: any) {
        this.form = this.normalizeForm(data);
        this.formImageFailed = false;
        this.formPreviewUrl = this.form.image_url || '';
    }
    public normalizeForm(data: any) {
        const normalized = { ...EMPTY(), ...(data || {}) };
        normalized.volume = normalized.volume || normalized.volume_ml || 0;
        normalized.taste_sweet = normalized.taste_sweet || normalized.sweet || 3;
        normalized.taste_acidity = normalized.taste_acidity || normalized.sour || 3;
        normalized.taste_body = normalized.taste_body || normalized.body || 3;
        normalized.stock = Number(normalized.stock || 0);
        normalized.delivery_available = normalized.delivery_available === true || normalized.delivery_available === 'true' || normalized.delivery_available === 1 || normalized.delivery_available === '1';
        return normalized;
    }
    public imageUrl(item: any) {
        if (!item || item._imageFailed) return '';
        return item.image_url || '';
    }
    public markImageFailed(item: any) {
        if (item) item._imageFailed = true;
    }
    public imageCredit(item: any) {
        const parts = [item?.image_provider, item?.image_license].filter(Boolean);
        return parts.length ? parts.join(' · ') : '이미지 없음';
    }
    public onFormImageChange(value?: string) {
        this.formImageFailed = false;
        this.formPreviewUrl = value || this.form?.image_url || '';
    }
    public markFormImageFailed() {
        this.formImageFailed = true;
        this.formPreviewUrl = '';
        void this.service.render();
    }
    public trackById(index: number, item: any) {
        return item?.id || index;
    }
    public trackByValue(index: number, value: any) {
        return value;
    }
    public statusLabel(s: string) {
        return ({ approved: '승인', pending: '대기', rejected: '거부' } as any)[s] || s;
    }
    public statusColor(s: string) {
        return ({ approved: 'bg-emerald-100 text-emerald-700', pending: 'bg-amber-100 text-amber-700', rejected: 'bg-rose-100 text-rose-700' } as any)[s] || 'bg-zinc-100 text-zinc-700';
    }
}
