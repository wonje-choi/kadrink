import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

declare const wiz: any;

export class Component implements OnInit {
    public loaded = false;
    public liquor: any = {};
    public users = 0;
    public breweries = 0;
    public news = 0;
    public latestLog: any = null;

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        const r = await wiz.call('stats', {});
        if (r?.code === 200) {
            this.liquor = r.data.liquor || {};
            this.users = r.data.users || 0;
            this.breweries = r.data.breweries || 0;
            this.news = r.data.news || 0;
            this.latestLog = r.data.latest_log;
        }
        this.loaded = true;
        await this.service.render();
    }
}
