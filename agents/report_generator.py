import os
from datetime import datetime
from typing import Dict, Any, List
import matplotlib
matplotlib.use('Agg') # Non-interactive backend for server/Streamlit environments
import matplotlib.pyplot as plt
import pandas as pd
from utils.logger import setup_logger

# ReportLab imports
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

logger = setup_logger("agents.report_generator")

class NumberedCanvas(canvas.Canvas):
    """Custom canvas to compute total page count and add headers/footers dynamically."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_elements(num_pages)
            super().showPage()
        super().save()

    def draw_page_elements(self, page_count: int):
        self.saveState()
        # Suppress header/footer on page 1 (cover page)
        if self._pageNumber == 1:
            self.restoreState()
            return

        # Header
        self.setFont("Helvetica-Bold", 8)
        self.setFillColor(colors.HexColor("#475569"))
        self.drawString(54, 750, "STARTUPSAGE AI — IDEA VALIDATION REPORT")
        self.setStrokeColor(colors.HexColor("#e2e8f0"))
        self.setLineWidth(0.5)
        self.line(54, 742, 558, 742)

        # Footer
        self.line(54, 50, 558, 50)
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        self.drawString(54, 38, f"Confidential Business Intelligence | Generated on {datetime.now().strftime('%Y-%m-%d')}")
        
        page_str = f"Page {self._pageNumber} of {page_count}"
        self.drawRightString(558, 38, page_str)
        self.restoreState()


class ReportGeneratorAgent:
    def __init__(self, reports_dir: str = "reports"):
        self.reports_dir = reports_dir
        os.makedirs(self.reports_dir, exist_ok=True)

    def generate_charts(self, analysis_id: int, data: Dict[str, Any]) -> Dict[str, str]:
        """Generates matplotlib charts and saves them as images. Returns mapping of chart type to path."""
        paths = {}
        market = data.get("market_research", {})
        financials = data.get("financial_insights", {})
        currency = market.get("currency_symbol", "$")
        
        # 1. TAM / SAM / SOM Market sizing chart
        try:
            tam = market.get("tam", 0)
            sam = market.get("sam", 0)
            som = market.get("som", 0)
            
            fig, ax = plt.subplots(figsize=(6, 2.5))
            labels = ['TAM', 'SAM', 'SOM']
            values = [tam, sam, som]
            
            # Use sleek colors
            bars = ax.barh(labels, values, color=['#1e293b', '#4f46e5', '#10b981'])
            
            # Formatting labels
            ax.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, p: f"{currency}{x:,.0f}"))
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            ax.spines['left'].set_color('#cbd5e1')
            ax.spines['bottom'].set_color('#cbd5e1')
            ax.tick_params(colors='#475569', labelsize=8)
            ax.set_title("Market Size Estimates (TAM, SAM, SOM)", fontsize=10, fontweight='bold', color='#1e293b', pad=10)
            
            # Value tags on bars
            for bar in bars:
                width = bar.get_width()
                if width > 0:
                    ax.text(width, bar.get_y() + bar.get_height()/2, f' {currency}{width:,.0f}',
                            va='center', ha='left', fontsize=8, fontweight='bold', color='#475569')
            
            plt.tight_layout()
            chart_path = os.path.join(self.reports_dir, f"market_{analysis_id}.png")
            plt.savefig(chart_path, dpi=200)
            plt.close()
            paths["market"] = chart_path
        except Exception as e:
            logger.error(f"Failed to generate market chart: {e}")

        # 2. Revenue & Net Profit 3-Year Projections Chart
        try:
            projs = financials.get("projections", [])
            if projs:
                years = [p.get("year", "") for p in projs]
                revenues = [p.get("revenue", 0) for p in projs]
                net_profits = [p.get("net_profit", 0) for p in projs]
                
                fig, ax = plt.subplots(figsize=(6, 3))
                x = range(len(years))
                width = 0.35
                
                ax.bar([i - width/2 for i in x], revenues, width, label='Projected Revenue', color='#4f46e5')
                ax.bar([i + width/2 for i in x], net_profits, width, label='Projected Net Profit', color='#10b981')
                
                ax.set_xticks(x)
                ax.set_xticklabels(years, fontsize=8, color='#475569')
                ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda x, p: f"{currency}{x:,.0f}"))
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.spines['left'].set_color('#cbd5e1')
                ax.spines['bottom'].set_color('#cbd5e1')
                ax.tick_params(colors='#475569', labelsize=8)
                ax.legend(frameon=False, fontsize=8, loc='upper left')
                ax.set_title("3-Year Revenue & Net Profit Outlook", fontsize=10, fontweight='bold', color='#1e293b', pad=10)
                
                plt.tight_layout()
                chart_path = os.path.join(self.reports_dir, f"projections_{analysis_id}.png")
                plt.savefig(chart_path, dpi=200)
                plt.close()
                paths["projections"] = chart_path
        except Exception as e:
            logger.error(f"Failed to generate projections chart: {e}")

        # 3. Risks Scatter Plot
        try:
            risks = financials.get("risks", [])
            if risks:
                factors = [r.get("factor", "")[:20] + "..." if len(r.get("factor", "")) > 20 else r.get("factor", "") for r in risks]
                impacts = [r.get("impact_score", 3) for r in risks]
                likelihoods = [r.get("likelihood_score", 3) for r in risks]
                
                fig, ax = plt.subplots(figsize=(6, 2.8))
                
                # Draw risk score quadrant backgrounds
                ax.axhspan(1, 3, 1, 3, color='#f0fdf4', alpha=0.5, zorder=0) # Low-Low (Green)
                ax.axhspan(3, 5, 3, 5, color='#fef2f2', alpha=0.5, zorder=0) # High-High (Red)
                ax.axhspan(1, 3, 3, 5, color='#fffbeb', alpha=0.5, zorder=0) # Low-High (Yellow)
                ax.axhspan(3, 5, 1, 3, color='#fffbeb', alpha=0.5, zorder=0) # High-Low (Yellow)
                
                scatter = ax.scatter(likelihoods, impacts, s=150, c='#ef4444', edgecolors='#b91c1c', linewidths=1.5, zorder=3)
                
                # Annotate labels
                for i, txt in enumerate(factors):
                    ax.annotate(f" {txt}", (likelihoods[i], impacts[i]), fontsize=7, color='#1e293b', fontweight='bold', zorder=4)
                
                ax.set_xlim(0.5, 5.5)
                ax.set_ylim(0.5, 5.5)
                ax.set_xlabel("Likelihood (1-5)", fontsize=8, color='#475569')
                ax.set_ylabel("Impact (1-5)", fontsize=8, color='#475569')
                ax.spines['top'].set_visible(False)
                ax.spines['right'].set_visible(False)
                ax.spines['left'].set_color('#cbd5e1')
                ax.spines['bottom'].set_color('#cbd5e1')
                ax.tick_params(colors='#475569', labelsize=8)
                ax.set_title("Operational Risk Severity Grid", fontsize=10, fontweight='bold', color='#1e293b', pad=10)
                
                plt.tight_layout()
                chart_path = os.path.join(self.reports_dir, f"risks_{analysis_id}.png")
                plt.savefig(chart_path, dpi=200)
                plt.close()
                paths["risks"] = chart_path
        except Exception as e:
            logger.error(f"Failed to generate risks chart: {e}")

        return paths

    def build_pdf(self, analysis_id: int, data: Dict[str, Any]) -> str:
        """Assembles generated text analyses and Matplotlib charts into a multi-page PDF."""
        pdf_path = os.path.join(self.reports_dir, f"report_{analysis_id}.pdf")
        
        # Generate chart images
        charts = self.generate_charts(analysis_id, data)
        
        inputs = data.get("inputs", {})
        market = data.get("market_research", {})
        competitors = data.get("competitor_analysis", {})
        swot = data.get("swot_analysis", {})
        financials = data.get("financial_insights", {})
        innovations = data.get("innovation_suggestions", {})
        
        doc = SimpleDocTemplate(
            pdf_path,
            pagesize=letter,
            rightMargin=54,
            leftMargin=54,
            topMargin=54,
            bottomMargin=54
        )
        
        # Style definition
        styles = getSampleStyleSheet()
        
        # Modify existing styles to avoid crashes
        styles['Normal'].textColor = colors.HexColor("#334155")
        styles['Normal'].fontSize = 10
        styles['Normal'].leading = 14
        
        # Add custom unique styles
        title_style = ParagraphStyle(
            'CoverTitle',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=32,
            leading=38,
            textColor=colors.HexColor("#1e293b"),
            spaceAfter=15
        )
        
        subtitle_style = ParagraphStyle(
            'CoverSubtitle',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=16,
            leading=22,
            textColor=colors.HexColor("#4f46e5"),
            spaceAfter=40
        )
        
        meta_style = ParagraphStyle(
            'CoverMeta',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=10,
            leading=16,
            textColor=colors.HexColor("#475569")
        )
        
        h1_style = ParagraphStyle(
            'SectionH1',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=18,
            leading=22,
            textColor=colors.HexColor("#1e293b"),
            spaceBefore=15,
            spaceAfter=10,
            keepWithNext=True
        )

        h2_style = ParagraphStyle(
            'SectionH2',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#4f46e5"),
            spaceBefore=10,
            spaceAfter=6,
            keepWithNext=True
        )
        
        body_style = styles['Normal']
        
        bullet_style = ParagraphStyle(
            'ReportBullet',
            parent=styles['Normal'],
            leftIndent=15,
            firstLineIndent=-10,
            spaceAfter=5
        )
        
        table_text_style = ParagraphStyle(
            'TableText',
            parent=styles['Normal'],
            fontSize=9,
            leading=12
        )
        
        table_header_style = ParagraphStyle(
            'TableHeader',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=colors.white
        )

        story = []
        
        # ------------------ PAGE 1: COVER PAGE ------------------
        story.append(Spacer(1, 100))
        story.append(Paragraph("StartupSage AI", subtitle_style))
        story.append(Paragraph(f"Startup Idea Validation &<br/>Business Analytics Report", title_style))
        story.append(Spacer(1, 10))
        
        # Colored Accent Bar
        accent_bar = Table([[""]], colWidths=[504], rowHeights=[4])
        accent_bar.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor("#4f46e5")),
            ('BOTTOMPADDING', (0,0), (-1,-1), 0),
            ('TOPPADDING', (0,0), (-1,-1), 0),
        ]))
        story.append(accent_bar)
        story.append(Spacer(1, 120))
        
        meta_text = f"""
        <b>Target Concept:</b> {inputs.get('startup_idea', 'N/A')}<br/>
        <b>Industry:</b> {inputs.get('industry', 'N/A')} | <b>Market:</b> {inputs.get('market', 'N/A')}<br/>
        <b>Starting Capital:</b> {market.get('currency_symbol', '$')}{inputs.get('budget', 0):,.2f}<br/>
        <b>Date Generated:</b> {datetime.now().strftime('%B %d, %Y')}<br/>
        <b>Prepared For:</b> StartupSage Member
        """
        story.append(Paragraph(meta_text, meta_style))
        story.append(PageBreak())
        
        # ------------------ PAGE 2: EXECUTIVE SUMMARY & MARKET ------------------
        story.append(Paragraph("Executive Summary & Market Sizing", h1_style))
        story.append(Spacer(1, 5))
        
        exec_summary = (
            f"This validation report evaluates the concept of \"{inputs.get('startup_idea')}\" "
            f"operating in the {inputs.get('industry')} sector targeting the {inputs.get('market')} market. "
            f"Using active market queries, our multi-agent model evaluates the consumer demand, analyzes competitor vulnerabilities, "
            f"models start-up budgets, and devises strategic roadmaps. Below is a structured analysis of the business opportunity."
        )
        story.append(Paragraph(exec_summary, body_style))
        story.append(Spacer(1, 10))
        
        story.append(Paragraph("Market Sizing & TAM / SAM / SOM Analysis", h2_style))
        story.append(Paragraph(market.get("market_size_explanation", ""), body_style))
        story.append(Spacer(1, 10))
        
        # Embed TAM/SAM/SOM chart
        if "market" in charts:
            story.append(Image(charts["market"], width=5*inch, height=2.08*inch))
            story.append(Spacer(1, 10))
            
        story.append(Paragraph("Market Dynamics & Growth Indicators", h2_style))
        story.append(Paragraph("<b>Primary Growth Drivers:</b>", body_style))
        for item in market.get("growth_drivers", []):
            story.append(Paragraph(f"• {item}", bullet_style))
        story.append(Spacer(1, 5))
        story.append(Paragraph("<b>Market Trends to Watch:</b>", body_style))
        for item in market.get("market_trends", []):
            story.append(Paragraph(f"• {item}", bullet_style))
            
        story.append(PageBreak())

        # ------------------ PAGE 3: COMPETITOR ANALYSIS ------------------
        story.append(Paragraph("Competitive Landscape", h1_style))
        story.append(Spacer(1, 5))
        
        comp_intro = (
            f"An analysis of top competitors in the {inputs.get('industry')} sector reveals various gaps and "
            f"differentiation vectors. The following matrix details features, pricing, and positioning of current players."
        )
        story.append(Paragraph(comp_intro, body_style))
        story.append(Spacer(1, 10))
        
        # Competitor Matrix Table
        # 504 points printable width
        col_widths = [80, 110, 110, 110, 94]
        table_data = [[
            Paragraph("Competitor", table_header_style),
            Paragraph("Core Strengths", table_header_style),
            Paragraph("Key Weaknesses", table_header_style),
            Paragraph("Pricing", table_header_style),
            Paragraph("Position", table_header_style)
        ]]
        
        for c in competitors.get("competitors", []):
            table_data.append([
                Paragraph(f"<b>{c.get('name', 'N/A')}</b>", table_text_style),
                Paragraph(c.get('strengths', 'N/A'), table_text_style),
                Paragraph(c.get('weaknesses', 'N/A'), table_text_style),
                Paragraph(c.get('pricing', 'N/A'), table_text_style),
                Paragraph(c.get('market_position', 'N/A'), table_text_style)
            ])
            
        comp_table = Table(table_data, colWidths=col_widths)
        comp_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 8),
            ('TOPPADDING', (0,0), (-1,-1), 8),
            ('LEFTPADDING', (0,0), (-1,-1), 6),
            ('RIGHTPADDING', (0,0), (-1,-1), 6),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
        ]))
        story.append(comp_table)
        story.append(Spacer(1, 15))
        
        story.append(Paragraph("Product-Market Gaps & Strategic Positioning", h2_style))
        story.append(Paragraph("<b>Market Gaps:</b>", body_style))
        for item in competitors.get("gaps_identified", []):
            story.append(Paragraph(f"• {item}", bullet_style))
            
        story.append(Spacer(1, 5))
        story.append(Paragraph("<b>Suggested Positioning Strategy:</b>", body_style))
        story.append(Paragraph(competitors.get("market_positioning_strategy", ""), body_style))
        
        story.append(PageBreak())

        # ------------------ PAGE 4: SWOT & STRATEGY ------------------
        story.append(Paragraph("SWOT Analysis Matrix", h1_style))
        story.append(Spacer(1, 5))
        
        # SWOT Grid
        # Left columns get 247, Right get 247. Total 494 + 10 margin
        swot_col_widths = [247, 247]
        
        s_p = "<br/>".join([f"• {x}" for x in swot.get("strengths", [])])
        w_p = "<br/>".join([f"• {x}" for x in swot.get("weaknesses", [])])
        o_p = "<br/>".join([f"• {x}" for x in swot.get("opportunities", [])])
        t_p = "<br/>".join([f"• {x}" for x in swot.get("threats", [])])
        
        swot_data = [
            [
                Paragraph("<b>STRENGTHS (Internal)</b><br/>" + s_p, table_text_style),
                Paragraph("<b>WEAKNESSES (Internal)</b><br/>" + w_p, table_text_style)
            ],
            [
                Paragraph("<b>OPPORTUNITIES (External)</b><br/>" + o_p, table_text_style),
                Paragraph("<b>THREATS (External)</b><br/>" + t_p, table_text_style)
            ]
        ]
        
        swot_table = Table(swot_data, colWidths=swot_col_widths)
        swot_table.setStyle(TableStyle([
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('GRID', (0,0), (-1,-1), 1, colors.HexColor("#e2e8f0")),
            ('BOTTOMPADDING', (0,0), (-1,-1), 12),
            ('TOPPADDING', (0,0), (-1,-1), 12),
            ('LEFTPADDING', (0,0), (-1,-1), 12),
            ('RIGHTPADDING', (0,0), (-1,-1), 12),
            ('BACKGROUND', (0,0), (0,0), colors.HexColor("#f0fdf4")), # Greenish for Strengths
            ('BACKGROUND', (1,0), (1,0), colors.HexColor("#fef2f2")), # Reddish for Weaknesses
            ('BACKGROUND', (0,1), (0,1), colors.HexColor("#eff6ff")), # Blueish for Opportunities
            ('BACKGROUND', (1,1), (1,1), colors.HexColor("#fffbeb")), # Yellowish for Threats
        ]))
        story.append(swot_table)
        story.append(Spacer(1, 15))
        
        story.append(Paragraph("SWOT Action Matrix (TOWS Strategy)", h2_style))
        
        plan = swot.get("strategic_action_plan", {})
        story.append(Paragraph("<b>Strength-Opportunity (SO) Strategies:</b>", body_style))
        for s in plan.get("so_strategies", []):
            story.append(Paragraph(s, bullet_style))
            
        story.append(Spacer(1, 5))
        story.append(Paragraph("<b>Weakness-Opportunity (WO) Strategies:</b>", body_style))
        for s in plan.get("wo_strategies", []):
            story.append(Paragraph(s, bullet_style))
            
        story.append(Spacer(1, 5))
        story.append(Paragraph("<b>Strength-Threat (ST) Strategies:</b>", body_style))
        for s in plan.get("st_strategies", []):
            story.append(Paragraph(s, bullet_style))
            
        story.append(Spacer(1, 5))
        story.append(Paragraph("<b>Weakness-Threat (WT) Strategies:</b>", body_style))
        for s in plan.get("wt_strategies", []):
            story.append(Paragraph(s, bullet_style))
            
        story.append(PageBreak())

        # ------------------ PAGE 5: FINANCIAL MODEL ------------------
        story.append(Paragraph("Financial Projections & Risk Modeling", h1_style))
        story.append(Spacer(1, 5))
        
        # Startup Launch Costs Table
        cost_currency = financials.get("currency_symbol", "$")
        story.append(Paragraph("<b>Startup Capital Allocation:</b>", body_style))
        
        cost_data = [[
            Paragraph("Expense Category", table_header_style),
            Paragraph("Allocated Budget", table_header_style)
        ]]
        
        for c in financials.get("startup_costs", []):
            cost_data.append([
                Paragraph(c.get("category", "N/A"), table_text_style),
                Paragraph(f"<b>{cost_currency}{c.get('amount', 0):,.2f}</b>", table_text_style)
            ])
        cost_data.append([
            Paragraph("<b>Total Estimated Startup Cost</b>", table_text_style),
            Paragraph(f"<b>{cost_currency}{financials.get('total_startup_cost', 0):,.2f}</b>", table_text_style)
        ])
        
        cost_table = Table(cost_data, colWidths=[350, 154])
        cost_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('ROWBACKGROUNDS', (0,1), (-1,-2), [colors.white, colors.HexColor("#f8fafc")]),
            ('BACKGROUND', (0,-1), (-1,-1), colors.HexColor("#cbd5e1")),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 10),
            ('RIGHTPADDING', (0,0), (-1,-1), 10),
        ]))
        story.append(cost_table)
        story.append(Spacer(1, 15))
        
        # Projections & Break-even Summary
        be = financials.get("break_even", {})
        be_text = (
            f"<b>Break-Even Targets:</b> Estimated break-even in <b>{be.get('months_to_breakeven', 'N/A')} months</b> "
            f"after launch, requiring a sales volume of <b>{be.get('target_units_or_customers', 'N/A')} customers/units</b> "
            f"based on pricing assumption: <i>{be.get('pricing_assumption', 'N/A')}</i>. "
            f"Monthly burn rate during startup phase is estimated at <b>{cost_currency}{be.get('monthly_burn_rate', 0):,.2f}/month</b>."
        )
        story.append(Paragraph(be_text, body_style))
        story.append(Spacer(1, 15))
        
        # Embed Projections Chart
        if "projections" in charts:
            story.append(Image(charts["projections"], width=5.5*inch, height=2.75*inch))
            
        story.append(PageBreak())
        
        # ------------------ PAGE 6: RISK ASSESSMENT & INNOVATION ------------------
        story.append(Paragraph("Risk Matrix & Product Roadmap", h1_style))
        story.append(Spacer(1, 5))
        
        if "risks" in charts:
            story.append(Image(charts["risks"], width=5*inch, height=2.33*inch))
            story.append(Spacer(1, 10))
            
        story.append(Paragraph("<b>Detailed Risk Mitigation Plans:</b>", body_style))
        for r in financials.get("risks", []):
            r_msg = f"<b>{r.get('factor')}</b> (Severity: {r.get('impact_score')}/5, Likelihood: {r.get('likelihood_score')}/5): {r.get('mitigation')}"
            story.append(Paragraph(f"• {r_msg}", bullet_style))
            
        story.append(Spacer(1, 15))
        story.append(Paragraph("MVP Feature Roadmap & Value Prop", h2_style))
        story.append(Paragraph(f"<b>Value Proposition:</b> {innovations.get('value_proposition')}", body_style))
        story.append(Paragraph(f"<b>Core USP:</b> {innovations.get('unique_selling_proposition')}", body_style))
        story.append(Spacer(1, 10))
        
        # Features Table
        feat_data = [[
            Paragraph("MVP Feature Module", table_header_style),
            Paragraph("Strategic Value & Purpose", table_header_style),
            Paragraph("Priority", table_header_style)
        ]]
        for f in innovations.get("mvp_features", []):
            priority_color = "#ef4444" if f.get("priority") == "High" else ("#f59e0b" if f.get("priority") == "Medium" else "#10b981")
            feat_data.append([
                Paragraph(f"<b>{f.get('feature')}</b>", table_text_style),
                Paragraph(f.get("description"), table_text_style),
                Paragraph(f"<font color='{priority_color}'><b>{f.get('priority')}</b></font>", table_text_style)
            ])
            
        feat_table = Table(feat_data, colWidths=[120, 304, 80])
        feat_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#1e293b")),
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor("#cbd5e1")),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor("#f8fafc")]),
            ('VALIGN', (0,0), (-1,-1), 'TOP'),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
            ('TOPPADDING', (0,0), (-1,-1), 6),
            ('LEFTPADDING', (0,0), (-1,-1), 8),
            ('RIGHTPADDING', (0,0), (-1,-1), 8),
        ]))
        story.append(feat_table)
        story.append(Spacer(1, 15))
        
        story.append(Paragraph("<b>Recommended Low-Cost Growth Hacks:</b>", body_style))
        for gh in innovations.get("growth_hacks", []):
            story.append(Paragraph(f"• {gh}", bullet_style))
            
        # Compile document
        logger.info(f"Building final document: {pdf_path}")
        doc.build(story, canvasmaker=NumberedCanvas)
        
        # Cleanup temporary chart files
        for chart_name, path in charts.items():
            try:
                # Keep them if Streamlit wants to display or delete them. Let's keep them in reports for history.
                pass
            except Exception:
                pass
                
        return pdf_path
