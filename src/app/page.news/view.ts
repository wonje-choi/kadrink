import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { NEWS_TYPES } from '@wiz/libs/portal/liquor/constants';

declare const wiz: any;

export class Component implements OnInit {
    public loaded = false;
    public rows: any[] = [];
    public total = 0;
    public page = 1;
    public dump = 12;
    public latestLog: any = null;
    public types = NEWS_TYPES;
    public filter: any = { text: '', type: '' };

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        const q = new URLSearchParams(location.search);
        if (q.get('type')) this.filter.type = q.get('type') as string;
        await this.search();
    }

    public async search(reset = true) {
        if (reset) this.page = 1;
        const r = await wiz.call('list', {
            ...this.filter,
            page: this.page,
            dump: this.dump,
        });
        if (r?.code === 200) {
            this.rows = r.data.rows || [];
            this.total = r.data.total || 0;
            this.latestLog = r.data.latest_log || null;
        }
        this.loaded = true;
        await this.service.render();
    }

    public async pickType(type: string) {
        this.filter.type = this.filter.type === type ? '' : type;
        await this.search();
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

    public get totalPages() {
        return Math.max(1, Math.ceil(this.total / this.dump));
    }

    public async goPage(page: number) {
        if (page < 1 || page > this.totalPages) return;
        this.page = page;
        await this.search(false);
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}
