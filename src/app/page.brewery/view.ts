import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { REGIONS } from '@wiz/libs/portal/liquor/constants';

declare const wiz: any;

export class Component implements OnInit {
    public loaded = false;
    public rows: any[] = [];
    public total = 0;
    public page = 1;
    public dump = 16;
    public regions = REGIONS;
    public filter: any = { text: '', region: '' };

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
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
        }
        this.loaded = true;
        await this.service.render();
    }

    public async pickRegion(region: string) {
        this.filter.region = this.filter.region === region ? '' : region;
        await this.search();
    }

    public goBrewery(id: string) {
        location.href = '/brewery/' + id;
    }

    public products(value: string): string[] {
        if (!value) return [];
        return value.split(',').map((v: string) => v.trim()).filter(Boolean).slice(0, 3);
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
