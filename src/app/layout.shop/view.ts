import { OnInit, OnDestroy } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';
import { Router, NavigationEnd } from '@angular/router';

export class Component implements OnInit, OnDestroy {

    public user: any = null;
    public ready: boolean = false;
    public mobileMenuOpen: boolean = false;
    public currentUrl: string = '/';
    private routerSub: any = null;

    constructor(public service: Service, private router: Router) { }

    public async ngOnInit() {
        await this.service.init();
        this.currentUrl = this.router.url || '/';
        await this.loadSession();
        this.routerSub = this.router.events.subscribe((evt: any) => {
            if (evt instanceof NavigationEnd) {
                this.currentUrl = evt.urlAfterRedirects || evt.url || '/';
                this.mobileMenuOpen = false;
                this.service.render();
            }
        });
        this.ready = true;
        await this.service.render();
    }

    public ngOnDestroy(): void {
        if (this.routerSub) this.routerSub.unsubscribe();
    }

    public async loadSession() {
        try {
            const resp = await fetch('/api/auth/me', { credentials: 'same-origin' });
            const data = await resp.json();
            this.user = (data && data.data && data.data.user) || null;
        } catch (e) {
            this.user = null;
        }
        await this.service.render();
    }

    public isAdmin(): boolean {
        return !!(this.user && this.user.role === 'admin');
    }

    public isActive(prefix: string): boolean {
        if (prefix === '/') return this.currentUrl === '/' || this.currentUrl === '';
        return this.currentUrl.indexOf(prefix) === 0;
    }

    public async logout() {
        try {
            const fd = new FormData();
            await fetch('/api/auth/logout', { method: 'POST', body: fd, credentials: 'same-origin' });
        } catch (e) { }
        this.user = null;
        location.href = '/';
    }

    public toggleMobileMenu() {
        this.mobileMenuOpen = !this.mobileMenuOpen;
        this.service.render();
    }

    public goLogin() {
        const back = encodeURIComponent(this.currentUrl || '/');
        location.href = '/login?redirect=' + back;
    }
}
