import { OnInit, OnDestroy } from '@angular/core';
import { Router, NavigationEnd } from '@angular/router';
import { Subscription } from 'rxjs';
import { Service } from '@wiz/libs/portal/season/service';
import {
    CATEGORIES, REGIONS, ABV_OPTIONS, TASTE_OPTIONS,
} from '@wiz/libs/portal/liquor/constants';
import { legalBadge, deliveryBadge } from '@wiz/libs/portal/liquor/compliance';

declare const wiz: any;
declare const WizRoute: any;

const TABS = [
    { value: 'info', label: '내 정보', icon: 'fa-user' },
    { value: 'favorites', label: '관심 상품', icon: 'fa-heart' },
    { value: 'recent', label: '최근 본 상품', icon: 'fa-clock-rotate-left' },
    { value: 'orders', label: '주문 내역', icon: 'fa-receipt' },
    { value: 'preferences', label: '취향 / 추천', icon: 'fa-sparkles' },
];

export class Component implements OnInit, OnDestroy {

    public tabs = TABS;
    public tab = 'info';

    public user: any = null;
    public profileForm: any = { name: '', mobile: '', address: '' };

    public favorites: any[] = [];
    public recents: any[] = [];
    public orders: any[] = [];

    public categories = CATEGORIES;
    public regions = REGIONS;
    public abvs = ABV_OPTIONS;
    public tastes = TASTE_OPTIONS;
    public prefs: any = { abv: '', taste: '', category: '', region: '' };
    public recommendItems: any[] = [];
    public recommendReason = '';

    private routerSub?: Subscription;

    constructor(public service: Service, private router: Router) { }

    public async ngOnInit() {
        await this.service.init();
        await this.loadInfo();
        this.tab = WizRoute.segment.tab || 'info';
        await this.loadTab();

        this.routerSub = this.router.events.subscribe(async (ev) => {
            if (ev instanceof NavigationEnd) {
                const newTab = WizRoute.segment.tab || 'info';
                if (newTab !== this.tab) {
                    this.tab = newTab;
                    await this.loadTab();
                }
            }
        });
    }

    public ngOnDestroy() {
        if (this.routerSub) this.routerSub.unsubscribe();
    }

    public goTab(t: string) {
        location.href = '/mypage/' + t;
    }

    public async loadInfo() {
        const res = await wiz.call('info', {});
        if (res?.code === 200) {
            this.user = res.data.user;
            this.profileForm = {
                name: this.user.name || '',
                mobile: this.user.mobile || '',
                address: this.user.address || '',
            };
            this.prefs = {
                abv: this.user.preferences?.abv || '',
                taste: this.user.preferences?.taste || '',
                category: this.user.preferences?.category || '',
                region: this.user.preferences?.region || '',
            };
        }
        await this.service.render();
    }

    public async loadTab() {
        if (this.tab === 'favorites') {
            const r = await wiz.call('favorites', {});
            this.favorites = r?.data?.items || [];
        } else if (this.tab === 'recent') {
            const r = await wiz.call('recents', {});
            this.recents = r?.data?.items || [];
        } else if (this.tab === 'orders') {
            const r = await wiz.call('orders', {});
            this.orders = r?.data?.rows || [];
        } else if (this.tab === 'preferences') {
            await this.loadRecommendations();
        }
        await this.service.render();
    }

    public async saveProfile() {
        const res = await wiz.call('update_profile', this.profileForm);
        if (res?.code === 200) {
            await this.service.alert.show({ title: '저장됨', message: '개인정보가 업데이트되었습니다.' });
            await this.loadInfo();
        } else {
            await this.service.alert.show({ title: '오류', message: res?.data?.message || '저장 실패' });
        }
    }

    public async savePreferences() {
        const res = await wiz.call('update_preferences', this.prefs);
        if (res?.code === 200) {
            await this.loadRecommendations();
            await this.service.alert.show({ title: '저장됨', message: '취향 정보가 반영되었습니다.' });
        }
        await this.service.render();
    }

    public async loadRecommendations() {
        const r = await wiz.call('recommendations', {});
        if (r?.code === 200) {
            this.recommendItems = r.data.items || [];
            this.recommendReason = r.data.reason || '';
        }
        await this.service.render();
    }

    public legal(item: any) { return legalBadge(item); }
    public delivery(item: any) { return deliveryBadge(item); }
    public formatPrice(p: any) { return p ? Number(p).toLocaleString('ko-KR') + '원' : '-'; }
    public goLiquor(id: string) { location.href = '/liquor/' + id; }
}
