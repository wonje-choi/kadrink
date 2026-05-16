import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import {
    CATEGORIES, LEGAL_CATEGORIES, REGIONS,
    SORT_OPTIONS, PAIRING_TAGS,
} from '@wiz/libs/portal/liquor/constants';
import { legalBadge, deliveryBadge } from '@wiz/libs/portal/liquor/compliance';

declare const wiz: any;

export class Component implements OnInit {

    public loaded = false;
    public rows: any[] = [];
    public total = 0;
    public page = 1;
    public dump = 24;
    public mobileFilterOpen = false;

    public categories = CATEGORIES;
    public legals = LEGAL_CATEGORIES;
    public regions = REGIONS;
    public sorts = SORT_OPTIONS;
    public pairingTags = PAIRING_TAGS;
    public breweries: any[] = [];

    public filter: any = {
        text: '',
        category: '',
        legal_category: '',
        region: '',
        brewery_id: '',
        abv_min: '',
        abv_max: '',
        price_min: '',
        price_max: '',
        delivery_only: '',
        pairing: '',
        sort: 'popular',
    };

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        // URL 쿼리 반영
        const q = new URLSearchParams(location.search);
        if (q.get('delivery')) this.filter.delivery_only = '1';
        if (q.get('sort')) this.filter.sort = q.get('sort') as string;
        if (q.get('category')) this.filter.category = q.get('category') as string;
        if (q.get('brewery_id')) this.filter.brewery_id = q.get('brewery_id') as string;
        await this.search();
    }

    public async search(reset = true) {
        if (reset) this.page = 1;
        const params: any = { ...this.filter, page: this.page, dump: this.dump };
        try {
            const res = await wiz.call('list', params);
            if (res && res.code === 200) {
                this.rows = res.data.rows || [];
                this.total = res.data.total || 0;
                this.breweries = res.data.breweries || [];
            }
        } catch (e) { }
        this.loaded = true;
        await this.service.render();
    }

    public async pickCategory(c: string) {
        this.filter.category = this.filter.category === c ? '' : c;
        await this.search();
    }

    public async pickPairing(t: string) {
        this.filter.pairing = this.filter.pairing === t ? '' : t;
        await this.search();
    }

    public async resetFilter() {
        this.filter = {
            text: '', category: '', legal_category: '', region: '',
            brewery_id: '', abv_min: '', abv_max: '', price_min: '', price_max: '',
            delivery_only: '', pairing: '', sort: 'popular',
        };
        await this.search();
    }

    public async toggleMobileFilter() {
        this.mobileFilterOpen = !this.mobileFilterOpen;
        await this.service.render();
    }

    public legal(item: any) { return legalBadge(item); }
    public delivery(item: any) { return deliveryBadge(item); }
    public formatPrice(p: any) { return p ? Number(p).toLocaleString('ko-KR') + '원' : '-'; }
    public goLiquor(id: string) { location.href = '/liquor/' + id; }

    public liquorImage(item: any) {
        if (!item || item._imageFailed) return '';
        return item.image_url || '';
    }

    public markImageFailed(item: any) {
        if (item) item._imageFailed = true;
    }

    public get totalPages() { return Math.max(1, Math.ceil(this.total / this.dump)); }

    public async goPage(p: number) {
        if (p < 1 || p > this.totalPages) return;
        this.page = p;
        await this.search(false);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}
