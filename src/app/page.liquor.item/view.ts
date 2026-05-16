import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { legalBadge, deliveryBadge, complianceNotice } from '@wiz/libs/portal/liquor/compliance';

declare const wiz: any;
declare const WizRoute: any;

export class Component implements OnInit {

    public loaded = false;
    public id = '';
    public item: any = null;
    public history: any[] = [];
    public reviews: any[] = [];
    public isFav = false;
    public quantity = 1;

    public newReview = { rating: 5, content: '' };

    public maxPrice = 0;
    public minPrice = 0;
    public midPrice = 0;
    public priceChartPoints: any[] = [];
    public priceLinePoints = '';
    public priceAreaPoints = '';

    constructor(public service: Service) { }

    public async ngOnInit() {
        await this.service.init();
        this.id = WizRoute.segment.id;
        await this.load();
    }

    public async load() {
        try {
            const res = await wiz.call('detail', { id: this.id });
            if (res && res.code === 200) {
                this.item = res.data.item;
                this.history = res.data.history || [];
                this.reviews = res.data.reviews || [];
                this.isFav = !!res.data.is_fav;
                this.preparePriceChart();
            } else {
                await this.service.alert.show({ title: '오류', message: res?.data?.message || '상품을 불러올 수 없습니다.' });
                location.href = '/liquor';
                return;
            }
        } catch (e) { }
        this.loaded = true;
        await this.service.render();
    }

    public async toggleFavorite() {
        const res = await wiz.call('favorite_toggle', { id: this.id });
        if (res?.code === 401) {
            await this.service.alert.show({ title: '로그인 필요', message: '관심 등록은 로그인 후 이용 가능합니다.' });
            location.href = '/login?redirect=' + encodeURIComponent(location.pathname);
            return;
        }
        if (res?.code === 200) {
            this.isFav = !!res.data.added;
            await this.service.render();
        }
    }

    public async submitReview() {
        if (!(this.newReview.content || '').trim()) {
            await this.service.alert.show({ title: '안내', message: '리뷰 내용을 입력해주세요.' });
            return;
        }
        const res = await wiz.call('review_create', {
            id: this.id,
            rating: this.newReview.rating,
            content: this.newReview.content,
        });
        if (res?.code === 401) {
            await this.service.alert.show({ title: '로그인 필요', message: '리뷰 작성은 로그인 후 이용 가능합니다.' });
            location.href = '/login?redirect=' + encodeURIComponent(location.pathname);
            return;
        }
        if (res?.code === 200) {
            this.reviews = res.data.reviews || [];
            this.newReview = { rating: 5, content: '' };
            await this.service.render();
        }
    }

    public async mockOrder() {
        const ok = await this.service.alert.show({
            title: '모의 주문 확인',
            message: '실제 결제·배송이 이뤄지지 않는 모의 주문입니다. 진행하시겠습니까?',
            action: { cancel: '취소', actionBtn: '주문하기' },
        });
        if (!ok) return;
        const res = await wiz.call('order_mock', { id: this.id, quantity: this.quantity });
        if (res?.code === 401) {
            location.href = '/login?redirect=' + encodeURIComponent(location.pathname);
            return;
        }
        if (res?.code === 200) {
            await this.service.alert.show({ title: '완료', message: res.data.message });
        } else {
            await this.service.alert.show({ title: '오류', message: res?.data?.message || '주문 실패' });
        }
    }

    public legal() { return this.item ? legalBadge(this.item) : null; }
    public delivery() { return this.item ? deliveryBadge(this.item) : null; }
    public compliance() { return this.item ? complianceNotice(this.item) : []; }

    public formatPrice(p: any) { return p ? Number(p).toLocaleString('ko-KR') + '원' : '-'; }

    public liquorImage() {
        if (!this.item || this.item._imageFailed) return '';
        return this.item.image_url || '';
    }

    public markImageFailed() {
        if (this.item) this.item._imageFailed = true;
    }

    public imageCredit() {
        if (!this.item?.image_url) return '';
        const parts = [
            this.item.image_provider,
            this.item.image_license,
            this.item.image_author,
        ].filter(Boolean);
        return parts.join(' · ');
    }

    public formatDate(value: any) {
        if (!value) return '-';
        const text = String(value);
        return text.length >= 10 ? text.substring(0, 10) : text;
    }

    public formatShortDate(value: any) {
        const date = this.formatDate(value);
        if (date === '-' || date.length < 10) return date;
        return date.substring(5).replace('-', '.');
    }

    public formatDelta(delta: number) {
        if (!delta) return '변동 없음';
        const prefix = delta > 0 ? '+' : '';
        return `${prefix}${Number(delta).toLocaleString('ko-KR')}원`;
    }

    public pricePeriod() {
        if (!this.priceChartPoints.length) return '-';
        const first = this.priceChartPoints[0];
        const last = this.priceChartPoints[this.priceChartPoints.length - 1];
        return `${first.date} - ${last.date}`;
    }

    private preparePriceChart() {
        const records = (this.history || [])
            .map((h: any) => ({
                ...h,
                price: Number(h.price) || 0,
                recorded_at: this.formatDate(h.recorded_at),
            }))
            .filter((h: any) => h.price > 0);

        this.history = records;

        if (!records.length) {
            this.maxPrice = 0;
            this.minPrice = 0;
            this.midPrice = 0;
            this.priceChartPoints = [];
            this.priceLinePoints = '';
            this.priceAreaPoints = '';
            return;
        }

        const prices = records.map((h: any) => h.price);
        this.maxPrice = Math.max(...prices);
        this.minPrice = Math.min(...prices);
        this.midPrice = Math.round((this.maxPrice + this.minPrice) / 2);

        const range = this.maxPrice - this.minPrice || 1;
        const lastIndex = Math.max(records.length - 1, 1);

        this.priceChartPoints = records.map((h: any, i: number) => {
            const previous = i > 0 ? records[i - 1].price : h.price;
            const x = records.length === 1 ? 50 : Number(((i / lastIndex) * 100).toFixed(2));
            const ratio = this.maxPrice === this.minPrice ? 0.5 : (h.price - this.minPrice) / range;
            const y = Number((90 - ratio * 80).toFixed(2));
            return {
                ...h,
                x,
                y,
                date: this.formatDate(h.recorded_at),
                label: this.formatShortDate(h.recorded_at),
                delta: h.price - previous,
            };
        });

        this.priceLinePoints = this.priceChartPoints.map((p: any) => `${p.x},${p.y}`).join(' ');
        if (this.priceChartPoints.length) {
            const first = this.priceChartPoints[0];
            const last = this.priceChartPoints[this.priceChartPoints.length - 1];
            this.priceAreaPoints = `${first.x},100 ${this.priceLinePoints} ${last.x},100`;
        }
    }

    public stars(n: number): number[] { return Array(n).fill(0); }

    public pairingList(): string[] {
        if (!this.item?.pairing) return [];
        return this.item.pairing.split(',').map((s: string) => s.trim()).filter(Boolean);
    }

    public ingredientList(): string[] {
        if (!this.item?.ingredients) return [];
        return this.item.ingredients.split(',').map((s: string) => s.trim()).filter(Boolean);
    }
}
