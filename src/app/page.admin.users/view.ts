import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

declare const wiz: any;

export class Component implements OnInit {
    public filter = { text: '', role: '' };
    public rows: any[] = [];
    public total = 0;

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        await this.load();
    }

    public async load() {
        const r = await wiz.call('list_users', this.filter);
        if (r?.code === 200) {
            this.rows = r.data.rows || [];
            this.total = r.data.total || 0;
        }
        await this.service.render();
    }
}
