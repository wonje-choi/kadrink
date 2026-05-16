import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

declare const wiz: any;

export class Component implements OnInit {
    public rows: any[] = [];
    public totalNews = 0;
    public busy = false;

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        await this.load();
    }

    public async load() {
        const r = await wiz.call('list_logs', {});
        if (r?.code === 200) {
            this.rows = r.data.rows || [];
            this.totalNews = r.data.total_news || 0;
        }
        await this.service.render();
    }

    public async runCrawl() {
        if (this.busy) return;
        this.busy = true;
        await this.service.render();

        const r = await wiz.call('run_crawl', {});
        this.busy = false;
        if (r?.code === 200) {
            await this.service.alert.show({
                title: '뉴스 업데이트 완료',
                message: `${r.data.message} (${r.data.created || 0}건 추가)`,
            });
            await this.load();
        } else {
            await this.service.alert.show({
                title: '수집 실패',
                message: r?.data?.message || '뉴스 수집 중 오류가 발생했습니다.',
            });
            await this.service.render();
        }
    }
}
