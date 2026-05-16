import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { CATEGORIES } from '@wiz/libs/portal/liquor/constants';
import { legalBadge, deliveryBadge, MOCK_NOTICE } from '@wiz/libs/portal/liquor/compliance';

declare const wiz: any;

export class Component implements OnInit {

    public loaded = false;
    public popular: any[] = [];
    public latest: any[] = [];
    public news: any[] = [];
    public breweries: any[] = [];

    public categories = ['전체', ...CATEGORIES];
    public activeCategory = '전체';
    public mockNotice = MOCK_NOTICE;

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        await this.load();
    }

    public async load() {
        try {
            const res = await wiz.call('main', {});
            if (res && res.code === 200) {
                this.popular = res.data.popular || [];
                this.latest = res.data.latest || [];
                this.news = res.data.news || [];
                this.breweries = res.data.breweries || [];
            }
        } catch (e) { }
        this.loaded = true;
        await this.service.render();
    }

    public async pickCategory(c: string) {
        this.activeCategory = c;
        await this.service.render();
        try {
            const res = await wiz.call('popular_by_category', {
                category: c === '전체' ? '' : c,
            });
            if (res && res.code === 200) this.popular = res.data.rows || [];
        } catch (e) { }
        await this.service.render();
    }

    public legal(item: any) { return legalBadge(item); }
    public delivery(item: any) { return deliveryBadge(item); }

    public formatPrice(p: any) {
        if (!p) return '-';
        return Number(p).toLocaleString('ko-KR') + '원';
    }

    public newsImage(item: any) {
        if (!item || item._imageFailed) return '';
        return item.display_image_url || item.image_url || '';
    }

    public markNewsImageFailed(item: any) {
        if (item) item._imageFailed = true;
    }

    public liquorImage(item: any) {
        if (!item || item._imageFailed) return '';
        return item.image_url || '';
    }

    public markLiquorImageFailed(item: any) {
        if (item) item._imageFailed = true;
    }

    public newsVisualClass(item: any) {
        return 'news-visual-' + (item?.visual_key || 'brewery');
    }

    public newsIcon(item: any) {
        return item?.visual_icon || 'fa-solid fa-wine-bottle';
    }

    public newsVisualLabel(item: any) {
        return item?.visual_label || item?.type || '우리술';
    }

    public goLiquor(id: string) { location.href = '/liquor/' + id; }
    public goBrewery(id: string) { location.href = '/brewery/' + id; }
}
