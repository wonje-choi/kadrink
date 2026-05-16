import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { legalBadge, deliveryBadge } from '@wiz/libs/portal/liquor/compliance';

declare const wiz: any;
declare const WizRoute: any;

export class Component implements OnInit {
    public loaded = false;
    public id = '';
    public item: any = null;
    public products: any[] = [];
    public news: any[] = [];

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        this.id = WizRoute.segment.id;
        await this.load();
    }

    public async load() {
        const r = await wiz.call('detail', { id: this.id });
        if (r?.code === 200) {
            this.item = r.data.item;
            this.products = r.data.products || [];
            this.news = r.data.news || [];
        } else {
            await this.service.alert.show({
                title: '오류',
                message: r?.data?.message || '양조장 정보를 불러올 수 없습니다.',
            });
            location.href = '/brewery';
            return;
        }
        this.loaded = true;
        await this.service.render();
    }

    public legal(item: any) { return legalBadge(item); }
    public delivery(item: any) { return deliveryBadge(item); }
    public formatPrice(price: any) { return price ? Number(price).toLocaleString('ko-KR') + '원' : '-'; }

    public liquorImage(item: any) {
        if (!item || item._imageFailed) return '';
        return item.image_url || '';
    }

    public markLiquorImageFailed(item: any) {
        if (item) item._imageFailed = true;
    }

    public productList(): string[] {
        if (!this.item?.main_products) return [];
        return this.item.main_products.split(',').map((v: string) => v.trim()).filter(Boolean);
    }

    public formatDate(value: any) {
        if (!value) return '-';
        const text = String(value);
        return text.length >= 10 ? text.substring(0, 10) : text;
    }

    public newsImage(item: any) {
        if (!item || item._imageFailed) return '';
        return item.display_image_url || item.image_url || '';
    }

    public markNewsImageFailed(item: any) {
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
}
